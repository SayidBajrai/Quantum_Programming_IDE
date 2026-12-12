"""
Flask entry point for OpenQASM 3 Web Compiler & Simulator
"""
from flask import Flask, render_template, request, jsonify, Response, redirect, url_for, send_file
from compiler.executor import compile_and_simulate
from compiler.parser import parse_qasm
from compiler.simulator import SUPPORTED_METHODS, describe_circuit
from utils.errors import CompilationError, SimulationError
import traceback
import io
import base64
import os
import sys

# Handle PyInstaller paths
if getattr(sys, 'frozen', False):
    # Running as compiled executable
    base_path = sys._MEIPASS
    template_folder = os.path.join(base_path, 'frontend', 'templates')
    static_folder = os.path.join(base_path, 'frontend', 'static')
else:
    # Running as script
    base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    template_folder = os.path.join(base_path, 'frontend', 'templates')
    static_folder = os.path.join(base_path, 'frontend', 'static')

app = Flask(__name__, 
            template_folder=template_folder,
            static_folder=static_folder)


def _ensure_frontend_assets():
    """Compile frontend/src TypeScript → static/js when running from source."""
    if getattr(sys, 'frozen', False):
        return
    ensure_path = os.path.join(base_path, 'scripts', 'ensure_frontend.py')
    if not os.path.isfile(ensure_path):
        return
    import importlib.util
    spec = importlib.util.spec_from_file_location('quanta_ensure_frontend', ensure_path)
    if not spec or not spec.loader:
        return
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    code = module.main(['--quiet-ok'])
    if code:
        raise RuntimeError(
            'Frontend TypeScript build failed. Install Node.js 18+ and run '
            '`python scripts/ensure_frontend.py --force` (or setup.bat).'
        )


# Dev / source launches rebuild stale JS. Frozen exes ship assets from compile*.bat.
_ensure_frontend_assets()


def get_saved_dir():
    """
    Get the path to the Saved directory.
    When running as compiled executable, save files next to the .exe.
    When running as script, save files in the static/Saved folder.
    """
    if getattr(sys, 'frozen', False):
        # Running as compiled executable - save next to the .exe
        exe_dir = os.path.dirname(sys.executable)
        saved_dir = os.path.join(exe_dir, 'Saved')
    else:
        # Running as script - use the static/Saved folder
        saved_dir = os.path.join(static_folder, 'Saved')
    return saved_dir

@app.route('/')
def index():
    """Redirect root to home page"""
    return redirect(url_for('home'))

@app.route('/config.json')
def get_config():
    """Serve config.json file"""
    try:
        if getattr(sys, 'frozen', False):
            # Running as compiled executable
            config_path = os.path.join(os.path.dirname(sys.executable), 'config.json')
        else:
            # Running as script
            config_path = os.path.join(base_path, 'config.json')
        
        if os.path.exists(config_path):
            from flask import send_file
            return send_file(config_path, mimetype='application/json')
        else:
            return jsonify({"error": "config.json not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/home')
def home():
    """Serve the home page"""
    return render_template('home.html')

@app.route('/compiler')
def compiler():
    """Serve the compiler page"""
    return render_template('compiler.html')

@app.route('/circuit')
def circuit():
    """Serve the circuit builder page"""
    return render_template('circuit.html')

@app.route('/circuit-diagram', methods=['POST'])
def circuit_diagram():
    """
    Generate circuit diagram from quantum code (OpenQASM 3 or Quanta)
    
    Expected JSON:
    {
        "code": "...",
        "language": "openqasm3",  // optional, defaults to "openqasm3"
        "keep_structure": false   // optional, Quanta structured QASM
    }
    
    Returns:
    {
        "success": true,
        "svg": "<svg>...</svg>"
    }
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({
                "success": False,
                "error": "No JSON data provided"
            }), 400
        
        code = data.get('code', '')
        language = data.get('language', 'openqasm3')  # Default to OpenQASM 3
        keep_structure = bool(data.get('keep_structure', False))
        
        if not code:
            return jsonify({
                "success": False,
                "error": "No code provided"
            }), 400
        
        # Validate language
        if language not in ['openqasm3', 'quanta']:
            return jsonify({
                "success": False,
                "error": f"Invalid language: {language}. Must be 'openqasm3' or 'quanta'"
            }), 400
        
        # Parse circuit using appropriate parser
        try:
            from compiler.parser import parse_qasm
            circuit = parse_qasm(code, language=language, keep_structure=keep_structure)
            
            if circuit is None:
                return jsonify({
                    "success": False,
                    "error": "OpenQASM 3 parser not available. Please install qiskit-qasm3-import."
                }), 400
            
            # Bind explicit parameters when provided; otherwise use π/2 only for
            # diagram rendering (never for simulation — see /compile).
            import math
            try:
                request_params = data.get('parameters') or {}
                if circuit.parameters:
                    from compiler.variational import bind_parameters
                    if request_params:
                        circuit_bound = bind_parameters(circuit, request_params, require_all=False)
                        if circuit_bound.parameters:
                            circuit_bound = circuit_bound.assign_parameters(
                                {p: math.pi / 2.0 for p in circuit_bound.parameters}
                            )
                    else:
                        circuit_bound = circuit.assign_parameters(
                            {param: math.pi / 2.0 for param in circuit.parameters}
                        )
                    text_diagram = str(circuit_bound.draw(output='text', fold=-1))
                    free = [str(getattr(p, 'name', p)) for p in circuit.parameters]
                else:
                    text_diagram = str(circuit.draw(output='text', fold=-1))
                    free = []
                return jsonify({
                    "success": True,
                    "text": text_diagram,
                    "format": "text",
                    "free_parameters": free,
                })
            except Exception as e:
                return jsonify({
                    "success": False,
                    "error": f"Failed to generate circuit diagram: {str(e)}"
                }), 500
        except CompilationError as e:
            return jsonify({
                "success": False,
                "error": f"Compilation error: {str(e)}"
            }), 400
        except Exception as e:
            return jsonify({
                "success": False,
                "error": f"Failed to parse circuit: {str(e)}"
            }), 400
        
        # # Generate SVG diagram
        # try:
        #     import matplotlib
        #     matplotlib.use('Agg')  # Use non-interactive backend
        #     import matplotlib.pyplot as plt
            
        #     # Draw circuit with matplotlib - fold=-1 prevents horizontal folding (removes » and «)
        #     fig = circuit.draw(output='mpl', fold=-1, style={'backgroundcolor': '#0f0f0f', 
        #                                                       'textcolor': '#10b981',
        #                                                       'gatecolor': '#10b981'})
            
        #     # Convert to SVG
        #     img_buffer = io.BytesIO()
        #     fig.savefig(img_buffer, format='svg', bbox_inches='tight', 
        #                facecolor='#0f0f0f', edgecolor='none', transparent=True)
        #     img_buffer.seek(0)
        #     svg_data = img_buffer.read().decode('utf-8')
        #     plt.close(fig)
            
        #     return jsonify({
        #         "success": True,
        #         "svg": svg_data
        #     })
        # except Exception as e:
            # Fallback to text representation
            try:
                # Use str() to convert TextDrawing to string - fold=-1 prevents horizontal folding
                text_diagram = str(circuit.draw(output='text', fold=-1))
                return jsonify({
                    "success": True,
                    "text": text_diagram,
                    "format": "text"
                })
            except Exception as e2:
                return jsonify({
                    "success": False,
                    "error": f"Failed to generate diagram: {str(e2)}"
                }), 500
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Unexpected error: {str(e)}"
        }), 500

@app.route('/download-circuit', methods=['POST'])
def download_circuit():
    """
    Download circuit diagram as PNG using PIL (Pillow) from text representation
    
    Expected JSON:
    {
        "code": "...",
        "language": "openqasm3"  // optional, defaults to "openqasm3"
    }
    
    Returns:
    PNG image file
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({
                "success": False,
                "error": "No JSON data provided"
            }), 400
        
        code = data.get('code', '')
        language = data.get('language', 'openqasm3')  # Default to OpenQASM 3
        keep_structure = bool(data.get('keep_structure', False))
        
        if not code:
            return jsonify({
                "success": False,
                "error": "No code provided"
            }), 400
        
        # Validate language
        if language not in ['openqasm3', 'quanta']:
            return jsonify({
                "success": False,
                "error": f"Invalid language: {language}. Must be 'openqasm3' or 'quanta'"
            }), 400
        
        # Parse circuit using appropriate parser
        try:
            from compiler.parser import parse_qasm
            circuit = parse_qasm(code, language=language, keep_structure=keep_structure)
            
            if circuit is None:
                lang_name = 'Quanta' if language == 'quanta' else 'OpenQASM 3'
                parser_pkg = 'quanta-lang' if language == 'quanta' else 'qiskit-qasm3-import'
                return jsonify({
                    "success": False,
                    "error": f"{lang_name} parser not available. Please install {parser_pkg}."
                }), 400
            
            # Bind parameters if circuit has input parameters
            if circuit.parameters:
                import math
                parameter_binds = {}
                for param in circuit.parameters:
                    parameter_binds[param] = math.pi / 2.0
                circuit = circuit.assign_parameters(parameter_binds)
        except CompilationError as e:
            return jsonify({
                "success": False,
                "error": f"Compilation error: {str(e)}"
            }), 400
        except Exception as e:
            return jsonify({
                "success": False,
                "error": f"Failed to parse circuit: {str(e)}"
            }), 400
        
        # Generate PNG using PIL from text representation
        try:
            from PIL import Image, ImageDraw, ImageFont
            
            # Get text representation of circuit with fold=-1 to prevent horizontal folding
            text = circuit.draw('text', fold=-1).single_string()
            
            # Choose a monospace font appropriate for quantum circuit diagrams
            # Quantum circuits use box-drawing characters, so we need Unicode support
            font = None
            used_font_name = "Default"
            
            # Scale factor for higher resolution (2x for better quality)
            scale_factor = 2
            base_font_size = 16  # Increased from 14 for better readability
            
            # Try local font file first
            local_font_path = os.path.join(base_path, 'font', 'DejaVuSansMono.ttf')
            if os.path.exists(local_font_path):
                try:
                    font = ImageFont.truetype(local_font_path, base_font_size * scale_factor)
                    used_font_name = "DejaVuSansMono"
                except (OSError, IOError):
                    pass
            
            # Fallback to system fonts if local font not available
            if font is None:
                font_names = [
                    "Consolas",           # Windows - excellent for technical diagrams
                    "Courier New",        # Cross-platform - widely available
                    "Liberation Mono",    # Linux - good Unicode support
                    "Menlo",              # macOS - good for technical text
                    "DejaVu Sans Mono",   # Linux fallback
                    "Courier",            # Generic fallback
                ]
                
                for font_name in font_names:
                    try:
                        font = ImageFont.truetype(font_name, base_font_size * scale_factor)
                        used_font_name = font_name
                        break
                    except (OSError, IOError):
                        continue
            
            if font is None:
                # For default font, we'll need to scale it differently
                font = ImageFont.load_default()
                used_font_name = "Default"
            
            # Calculate accurate image size using actual text dimensions
            lines = text.split('\n')
            if not lines:
                lines = ['']
            
            # Create a temporary image to measure text accurately
            temp_img = Image.new("RGB", (1, 1), "white")
            temp_draw = ImageDraw.Draw(temp_img)
            
            # Use textbbox for modern PIL, fallback to getsize for older versions
            try:
                # Modern PIL (10.0.0+)
                # Get actual bounding box of the multiline text
                bbox = temp_draw.textbbox((0, 0), text, font=font)
                text_width = bbox[2] - bbox[0]
                text_height = bbox[3] - bbox[1]
            except (AttributeError, TypeError):
                # Older PIL versions or fallback
                try:
                    # Try to get character dimensions
                    bbox = font.getbbox('A')
                    char_width = bbox[2] - bbox[0]
                    char_height = bbox[3] - bbox[1]
                except (AttributeError, TypeError):
                    try:
                        char_width, char_height = font.getsize('A')
                    except:
                        char_width, char_height = 8 * scale_factor, 16 * scale_factor  # Fallback dimensions
                
                # Calculate from lines
                max_line_width = max(len(line) for line in lines) if lines else 0
                text_width = char_width * max_line_width
                text_height = char_height * len(lines)
            
            # Add padding (scaled)
            padding = 20 * scale_factor
            width = int(text_width) + padding * 2
            height = int(text_height) + padding * 2
            
            # Ensure minimum size
            width = max(width, 200 * scale_factor)
            height = max(height, 100 * scale_factor)
            
            # Create high-resolution image
            img = Image.new("RGB", (width, height), "white")
            draw = ImageDraw.Draw(img)
            
            # Draw text with scaled padding
            draw.multiline_text((padding, padding), text, fill="black", font=font, spacing=0)
            
            # Save to BytesIO buffer as PNG with high quality
            img_buffer = io.BytesIO()
            # Save with optimize=False for faster encoding, but keep high quality
            img.save(img_buffer, format='png', optimize=False)
            img_buffer.seek(0)
            
            # Sanitize font name for filename (replace spaces with underscores)
            font_filename = used_font_name.replace(' ', '_')
            filename = f'circuit_{font_filename}.png'
            
            # Return PNG file
            return Response(
                img_buffer.getvalue(),
                mimetype='image/png',
                headers={
                    'Content-Disposition': f'attachment; filename={filename}'
                }
            )
        except Exception as e:
            return jsonify({
                "success": False,
                "error": f"Failed to generate PNG: {str(e)}"
            }), 500
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Unexpected error: {str(e)}"
        }), 500

@app.route('/saved-files', methods=['GET'])
def get_saved_files():
    """
    Get list of .qasm, .qasm3, and .qta files in the Saved folder
    """
    try:
        saved_dir = get_saved_dir()
        files = []
        
        if os.path.exists(saved_dir):
            for filename in os.listdir(saved_dir):
                if filename.endswith('.qasm') or filename.endswith('.qasm3') or filename.endswith('.qta'):
                    files.append({
                        'filename': filename,
                        'name': filename,
                    })
        
        return jsonify({
            "success": True,
            "files": sorted(files, key=lambda x: x['filename'].lower())
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/save-file', methods=['POST'])
def save_file():
    """
    Save OpenQASM 3 code to a file in the Saved folder
    
    Expected JSON:
    {
        "filename": "example.qasm",
        "code": "..."
    }
    
    Returns:
    {
        "success": true,
        "message": "File saved successfully"
    }
    """
    try:
        import os
        data = request.get_json()
        if not data:
            return jsonify({
                "success": False,
                "error": "No JSON data provided"
            }), 400
        
        filename = data.get('filename', '').strip()
        code = data.get('code', '')
        language = data.get('language', 'openqasm3')  # Get language to determine extension
        
        if not filename:
            return jsonify({
                "success": False,
                "error": "No filename provided"
            }), 400
        
        if not code:
            return jsonify({
                "success": False,
                "error": "No code provided"
            }), 400
        
        # Ensure filename ends with correct extension based on language
        if language == 'quanta':
            if not filename.endswith('.qta'):
                filename += '.qta'
        else:
            if not filename.endswith('.qasm') and not filename.endswith('.qasm3'):
                filename += '.qasm'
        
        # Sanitize filename (remove path traversal attempts)
        filename = os.path.basename(filename)
        if not filename or filename in ['.', '..']:
            return jsonify({
                "success": False,
                "error": "Invalid filename"
            }), 400
        
        # Get the Saved directory path
        saved_dir = get_saved_dir()
        os.makedirs(saved_dir, exist_ok=True)
        
        code = code.replace('\r\n', '\n').replace('\r', '\n')
        
        # Full file path
        file_path = os.path.join(saved_dir, filename)
        
        # Write the file with Unix line endings to avoid Windows CRLF doubling
        with open(file_path, 'w', encoding='utf-8', newline='\n') as f:
            f.write(code)
        
        return jsonify({
            "success": True,
            "message": f"File '{filename}' saved successfully"
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Failed to save file: {str(e)}"
        }), 500

@app.route('/check-file-exists', methods=['POST'])
def check_file_exists():
    """
    Check if a file exists in the Saved folder
    
    Expected JSON:
    {
        "filename": "example.qasm"
    }
    
    Returns:
    {
        "exists": true/false
    }
    """
    try:
        import os
        data = request.get_json()
        if not data:
            return jsonify({
                "exists": False
            }), 400
        
        filename = data.get('filename', '').strip()
        if not filename:
            return jsonify({
                "exists": False
            }), 400
        
        # Check if filename already has an extension, if not try common extensions
        if not (filename.endswith('.qasm') or filename.endswith('.qasm3') or filename.endswith('.qta')):
            # Try .qasm first, then .qta if .qasm doesn't exist
            saved_dir = get_saved_dir()
            qasm_path = os.path.join(saved_dir, filename + '.qasm')
            qta_path = os.path.join(saved_dir, filename + '.qta')
            
            if os.path.exists(qasm_path):
                filename += '.qasm'
            elif os.path.exists(qta_path):
                filename += '.qta'
            else:
                # Default to .qasm if neither exists
                filename += '.qasm'
        
        # Sanitize filename
        filename = os.path.basename(filename)
        
        # Get the Saved directory path
        saved_dir = get_saved_dir()
        file_path = os.path.join(saved_dir, filename)
        
        exists = os.path.exists(file_path)
        
        return jsonify({
            "exists": exists
        })
        
    except Exception as e:
        return jsonify({
            "exists": False
        }), 500

@app.route('/delete-file', methods=['POST'])
def delete_file():
    """
    Delete a file from the Saved folder
    
    Expected JSON:
    {
        "filename": "example.qasm"
    }
    
    Returns:
    {
        "success": true,
        "message": "File deleted successfully"
    }
    """
    try:
        import os
        data = request.get_json()
        if not data:
            return jsonify({
                "success": False,
                "error": "No JSON data provided"
            }), 400
        
        filename = data.get('filename', '').strip()
        if not filename:
            return jsonify({
                "success": False,
                "error": "No filename provided"
            }), 400
        
        # Sanitize filename
        filename = os.path.basename(filename)
        if not filename or filename in ['.', '..']:
            return jsonify({
                "success": False,
                "error": "Invalid filename"
            }), 400
        
        # Get the Saved directory path
        saved_dir = get_saved_dir()
        file_path = os.path.join(saved_dir, filename)
        
        if not os.path.exists(file_path):
            return jsonify({
                "success": False,
                "error": "File not found"
            }), 404
        
        # Delete the file
        os.remove(file_path)
        
        return jsonify({
            "success": True,
            "message": f"File '{filename}' deleted successfully"
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Failed to delete file: {str(e)}"
        }), 500

@app.route('/rename-file', methods=['POST'])
def rename_file():
    """
    Rename a file in the Saved folder
    
    Expected JSON:
    {
        "oldFilename": "example.qasm",
        "newFilename": "newname"
    }
    
    Returns:
    {
        "success": true,
        "message": "File renamed successfully"
    }
    """
    try:
        import os
        data = request.get_json()
        if not data:
            return jsonify({
                "success": False,
                "error": "No JSON data provided"
            }), 400
        
        oldFilename = data.get('oldFilename', '').strip()
        newFilename = data.get('newFilename', '').strip()
        
        if not oldFilename or not newFilename:
            return jsonify({
                "success": False,
                "error": "Both old and new filenames are required"
            }), 400
        
        # Determine extension based on old filename extension
        oldExt = os.path.splitext(oldFilename)[1]
        if oldExt == '.qta':
            if not newFilename.endswith('.qta'):
                newFilename += '.qta'
        else:
            # Default to .qasm for .qasm and .qasm3 files
            if not newFilename.endswith('.qasm') and not newFilename.endswith('.qasm3'):
                newFilename += '.qasm'
        
        # Sanitize filenames
        oldFilename = os.path.basename(oldFilename)
        newFilename = os.path.basename(newFilename)
        
        if not oldFilename or oldFilename in ['.', '..'] or not newFilename or newFilename in ['.', '..']:
            return jsonify({
                "success": False,
                "error": "Invalid filename"
            }), 400
        
        # Get the Saved directory path
        saved_dir = get_saved_dir()
        old_path = os.path.join(saved_dir, oldFilename)
        new_path = os.path.join(saved_dir, newFilename)
        
        if not os.path.exists(old_path):
            return jsonify({
                "success": False,
                "error": "File not found"
            }), 404
        
        if os.path.exists(new_path):
            return jsonify({
                "success": False,
                "error": "A file with the new name already exists"
            }), 400
        
        # Rename the file
        os.rename(old_path, new_path)
        
        return jsonify({
            "success": True,
            "message": f"File renamed from '{oldFilename}' to '{newFilename}' successfully"
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Failed to rename file: {str(e)}"
        }), 500

@app.route('/compile-to-qasm', methods=['POST'])
def compile_to_qasm():
    """
    Compile Quanta source to OpenQASM 3.

    Expected JSON:
    {
        "code": "...",
        "keep_structure": false  // optional
    }
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({"success": False, "error": "No JSON data provided"}), 400

        code = data.get('code', '')
        keep_structure = bool(data.get('keep_structure', False))
        include_both = bool(data.get('include_both', False))

        if not code:
            return jsonify({"success": False, "error": "No code provided"}), 400

        from compiler.quanta_helpers import compile_quanta_to_qasm, compile_quanta_both, quanta_error_to_dict
        from quanta.errors import QuantaError

        if include_both:
            both = compile_quanta_both(code)
            return jsonify({
                "success": True,
                "qasm_flat": both["qasm_flat"],
                "qasm_structured": both["qasm_structured"],
                "keep_structure": keep_structure,
            })

        qasm = compile_quanta_to_qasm(code, keep_structure=keep_structure)
        return jsonify({"success": True, "qasm": qasm, "keep_structure": keep_structure})

    except ImportError as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except QuantaError as e:
        info = quanta_error_to_dict(e)
        return jsonify({"success": False, **info}), 400
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/check-quanta', methods=['POST'])
def check_quanta_endpoint():
    """
    Check Quanta source for syntax/semantic errors.

    Expected JSON: {"code": "..."}

    Returns: {"valid": true} or {"valid": false, "error": "...", "line": N, "column": N}
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({"valid": False, "error": "No JSON data provided"}), 400

        code = data.get('code', '')
        if not code:
            return jsonify({"valid": True})

        from compiler.quanta_helpers import check_quanta
        result = check_quanta(code)
        status = 200 if result.get("valid") else 400
        return jsonify(result), status

    except ImportError as e:
        return jsonify({"valid": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"valid": False, "error": str(e)}), 500


@app.route('/debug-prints', methods=['POST'])
def debug_prints():
    """
    Run Quanta in statevector simulator and return Print() output.

    Expected JSON: {"code": "..."}

    Returns: {"success": true, "output": "..."}
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({"success": False, "error": "No JSON data provided"}), 400

        code = data.get('code', '')
        if not code:
            return jsonify({"success": False, "error": "No code provided"}), 400

        from compiler.quanta_helpers import get_debug_prints, quanta_error_to_dict
        from quanta.errors import QuantaError

        from compiler.quanta_helpers import get_debug_prints_structured

        result = get_debug_prints_structured(code)
        return jsonify({"success": True, **result})

    except ImportError as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except QuantaError as e:
        info = quanta_error_to_dict(e)
        return jsonify({"success": False, **info}), 400
    except RuntimeError as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/list-functions', methods=['GET'])
def list_functions_endpoint():
    """List documented Quanta built-in functions for autocomplete."""
    try:
        category = request.args.get('category')
        from compiler.quanta_helpers import get_all_function_docs
        docs = get_all_function_docs(category)
        return jsonify({"success": True, "functions": docs})
    except ImportError as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/list-user-functions', methods=['POST'])
def list_user_functions_endpoint():
    """List user-defined gate/func docs from /// comments in source."""
    try:
        data = request.get_json() or {}
        source = data.get('source', '')
        if not source:
            return jsonify({"success": True, "functions": []})
        from compiler.quanta_helpers import get_user_function_docs_list

        docs = get_user_function_docs_list(source)
        return jsonify({"success": True, "functions": docs})
    except ImportError as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/quanta-version', methods=['GET'])
def quanta_version_endpoint():
    """Return installed quanta-lang version info."""
    try:
        from compiler.quanta_helpers import get_quanta_version_info

        return jsonify({"success": True, **get_quanta_version_info()})
    except ImportError as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/window-control', methods=['POST'])
def window_control_endpoint():
    """Move, resize, minimise, maximise or close the app window (local requests only)."""
    if request.remote_addr not in ('127.0.0.1', '::1'):
        return jsonify({"success": False, "supported": False, "error": "Forbidden"}), 403
    from utils.window_control import control_window

    data = request.get_json(silent=True) or {}
    direction = data.get('direction')
    return jsonify(control_window(
        str(data.get('action', '')),
        str(data.get('title', '')),
        str(direction) if direction is not None else None,
    ))


@app.route('/compile-stats', methods=['POST'])
def compile_stats_endpoint():
    """Return QASM compile statistics for Quanta source."""
    try:
        data = request.get_json() or {}
        code = data.get('code', '')
        if not code:
            return jsonify({"success": False, "error": "No code provided"}), 400
        from compiler.quanta_helpers import get_compile_stats, quanta_error_to_dict
        from quanta.errors import QuantaError

        stats = get_compile_stats(code)
        return jsonify({"success": True, "stats": stats})
    except ImportError as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except QuantaError as e:
        info = quanta_error_to_dict(e)
        return jsonify({"success": False, **info}), 400
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/function-docs', methods=['POST'])
def function_docs_endpoint():
    """
    Get hover documentation for a Quanta function or gate.

    JSON: {"name": "QAdd", "source": "..."}  — source optional for user /// docs
    Omit name to get all built-in docs.
    """
    try:
        data = request.get_json() or {}
        name = data.get('name')
        source = data.get('source', '')
        from compiler.quanta_helpers import get_function_documentation

        doc = get_function_documentation(name=name, source=source or None)
        if name and doc is None:
            return jsonify({"success": False, "error": "Not found"}), 404
        return jsonify({"success": True, "doc": doc})
    except ImportError as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/analyze', methods=['POST'])
def analyze_endpoint():
    """
    Analyze a quantum program and return circuit metrics without simulating.

    JSON: {"code": "...", "language": "openqasm3" | "quanta"}
    """
    try:
        data = request.get_json() or {}
        code = data.get('code', '')
        language = data.get('language', 'openqasm3')

        if not code.strip():
            return jsonify({"success": False, "error": "No code provided"}), 400
        if language not in ('openqasm3', 'quanta'):
            return jsonify({"success": False, "error": f"Invalid language: {language}"}), 400

        circuit = parse_qasm(code, language=language)
        if circuit is None:
            return jsonify({
                "success": False,
                "error": "Parser not available. Install qiskit-qasm3-import."
            }), 400

        return jsonify({"success": True, "metrics": describe_circuit(circuit)})
    except CompilationError as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


def _parse_run_options(data):
    """Shared option parsing for /compile and related endpoints."""
    from compiler.limits import clamp_shots

    code = data.get('code', '')
    shots = clamp_shots(data.get('shots', 1024))
    language = data.get('language', 'openqasm3')
    seed = data.get('seed')
    method = data.get('method', 'automatic')
    optimization_level = data.get('optimization_level', 1)
    noise_level = data.get('noise_level', 0.0)
    parameters = data.get('parameters') or {}
    noise_options = data.get('noise_options') or {}
    mitigate_readout = bool(data.get('mitigate_readout', False))
    zne = bool(data.get('zne', False))
    compare_ideal = bool(data.get('compare_ideal', False))
    hardware_backend = data.get('hardware_backend') or data.get('backend') or 'aer'

    if language not in ['openqasm3', 'quanta']:
        raise ValueError(f"Invalid language: {language}. Must be 'openqasm3' or 'quanta'")
    if not code:
        raise ValueError("No code provided")
    if seed in ('', 'null'):
        seed = None
    if seed is not None:
        seed = int(seed)
    if method not in SUPPORTED_METHODS:
        raise ValueError(f"Invalid simulation method: {method}")
    try:
        optimization_level = max(0, min(3, int(optimization_level)))
    except (TypeError, ValueError):
        optimization_level = 1
    try:
        noise_level = max(0.0, min(0.5, float(noise_level)))
    except (TypeError, ValueError):
        noise_level = 0.0
    # Coerce parameter values to float
    coerced = {}
    for k, v in (parameters or {}).items():
        try:
            coerced[str(k)] = float(v)
        except (TypeError, ValueError):
            continue
    return {
        "code": code,
        "shots": shots,
        "language": language,
        "seed": seed,
        "method": method,
        "optimization_level": optimization_level,
        "noise_level": noise_level,
        "parameters": coerced,
        "noise_options": noise_options,
        "mitigate_readout": mitigate_readout,
        "zne": zne,
        "compare_ideal": compare_ideal,
        "hardware_backend": hardware_backend,
    }


@app.route('/compile', methods=['POST'])
def compile():
    """Compile and simulate quantum code (OpenQASM 3 or Quanta)."""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"success": False, "error": "No JSON data provided"}), 400

        try:
            opts = _parse_run_options(data)
        except ValueError as e:
            return jsonify({"success": False, "error": str(e)}), 400
        except (TypeError,) as e:
            return jsonify({"success": False, "error": str(e)}), 400

        from compiler.worker import run_in_worker
        from compiler.limits import ResourceLimitError

        try:
            result = run_in_worker(
                "compile_and_simulate",
                kwargs={
                    "code": opts["code"],
                    "shots": opts["shots"],
                    "language": opts["language"],
                    "seed": opts["seed"],
                    "method": opts["method"],
                    "optimization_level": opts["optimization_level"],
                    "noise_level": opts["noise_level"],
                    "parameters": opts["parameters"],
                    "noise_options": opts["noise_options"],
                    "mitigate_readout": opts["mitigate_readout"],
                    "zne": opts["zne"],
                    "compare_ideal": opts["compare_ideal"],
                    "hardware_backend": opts["hardware_backend"],
                },
            )
        except ResourceLimitError as e:
            return jsonify({
                "success": False,
                "error": str(e),
                "code": getattr(e, "code", "resource_limit"),
            }), 413

        return jsonify({"success": True, **result})

    except CompilationError as e:
        return jsonify({"success": False, "error": f"Compilation error: {str(e)}"}), 400
    except SimulationError as e:
        return jsonify({"success": False, "error": f"Simulation error: {str(e)}"}), 500
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Unexpected error: {str(e)}",
            "traceback": traceback.format_exc(),
        }), 500


@app.route('/variational', methods=['POST'])
def variational():
    """Parameter listing, expectation, sweep, or optimize."""
    try:
        data = request.get_json() or {}
        code = data.get('code', '')
        if not code:
            return jsonify({"success": False, "error": "No code provided"}), 400
        language = data.get('language', 'openqasm3')
        action = data.get('action', 'expect')
        from compiler.worker import run_in_worker
        from compiler.limits import ResourceLimitError

        try:
            result = run_in_worker(
                "run_variational",
                kwargs={
                    "code": code,
                    "language": language,
                    "action": action,
                    "parameters": data.get('parameters') or {},
                    "hamiltonian": data.get('hamiltonian'),
                    "sweep": data.get('sweep'),
                    "optimize": data.get('optimize'),
                    "shots": data.get('shots', 1024),
                    "seed": data.get('seed'),
                    "method": data.get('method', 'automatic'),
                    "optimization_level": data.get('optimization_level', 1),
                    "noise_level": data.get('noise_level', 0.0),
                    "noise_options": data.get('noise_options') or {},
                },
            )
        except ResourceLimitError as e:
            return jsonify({
                "success": False,
                "error": str(e),
                "code": getattr(e, "code", "resource_limit"),
            }), 413
        return jsonify({"success": True, **result})
    except SimulationError as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/debug-step', methods=['POST'])
def debug_step():
    """Layer-by-layer state debugger for OpenQASM and Quanta."""
    try:
        data = request.get_json() or {}
        code = data.get('code', '')
        if not code:
            return jsonify({"success": False, "error": "No code provided"}), 400
        from compiler.worker import run_in_worker
        from compiler.limits import ResourceLimitError

        try:
            result = run_in_worker(
                "debug_step_circuit",
                kwargs={
                    "code": code,
                    "language": data.get('language', 'openqasm3'),
                    "step": data.get('step'),
                    "parameters": data.get('parameters') or {},
                },
            )
        except ResourceLimitError as e:
            return jsonify({
                "success": False,
                "error": str(e),
                "code": getattr(e, "code", "resource_limit"),
            }), 413
        return jsonify({"success": True, **result})
    except SimulationError as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/transpile-preview', methods=['POST'])
def transpile_preview_route():
    """Show transpiled circuit beside original with coupling-map metrics."""
    try:
        data = request.get_json() or {}
        code = data.get('code', '')
        if not code:
            return jsonify({"success": False, "error": "No code provided"}), 400
        circuit = parse_qasm(code, language=data.get('language', 'openqasm3'))
        if circuit is None:
            return jsonify({"success": False, "error": "Parser unavailable"}), 400
        from compiler.transpile_info import transpile_preview

        result = transpile_preview(
            circuit,
            coupling_map=data.get('coupling_map', 'fully_connected'),
            optimization_level=data.get('optimization_level', 1),
            parameters=data.get('parameters') or {},
        )
        return jsonify({"success": True, **result})
    except SimulationError as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/coupling-maps', methods=['GET'])
def coupling_maps():
    from compiler.transpile_info import list_coupling_maps
    return jsonify({"success": True, "maps": list_coupling_maps()})


@app.route('/fake-backends', methods=['GET'])
def fake_backends():
    from compiler.noise_models import list_fake_backends, FAKE_BACKEND_ALIASES
    return jsonify({
        "success": True,
        "available": list_fake_backends(),
        "aliases": list(FAKE_BACKEND_ALIASES.keys()),
    })


@app.route('/hardware-backends', methods=['GET'])
def hardware_backends():
    from compiler.hardware import list_backends
    return jsonify({"success": True, **list_backends()})


@app.route('/builder/parse', methods=['POST'])
def builder_parse():
    """Parse QASM / Quanta / Qiskit Python / JSON onto Circuit Builder canvas JSON."""
    try:
        data = request.get_json() or {}
        code = data.get('code', '')
        if not code:
            return jsonify({"success": False, "error": "No code provided"}), 400
        from compiler.circuit_io import parse_circuit_to_builder
        state = parse_circuit_to_builder(
            code,
            fmt=data.get('format'),
            filename=data.get('filename'),
            language=data.get('language'),
        )
        return jsonify({"success": True, **state})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400


@app.route('/builder/export', methods=['POST'])
def builder_export():
    """Export circuit as QASM, Qiskit Python, quantikz LaTeX, SVG, JSON, or text."""
    try:
        data = request.get_json() or {}
        fmt = (data.get('format') or 'python').lower()
        code = data.get('code', '')
        state = data.get('state')
        if state and not code:
            from compiler.circuit_io import builder_state_to_qasm
            code = builder_state_to_qasm(state)
        if not code and fmt not in ('json',):
            return jsonify({"success": False, "error": "No code or state provided"}), 400

        from compiler.circuit_io import (
            builder_state_to_qasm,
            export_builder_json,
            export_qiskit_python,
            export_quantikz,
            export_svg,
            export_text,
        )

        if fmt == 'json':
            if not state:
                return jsonify({"success": False, "error": "JSON export requires builder state"}), 400
            return jsonify({"success": True, "format": "json", "content": export_builder_json(state)})

        if fmt == 'qasm':
            if state:
                return jsonify({"success": True, "format": "qasm", "content": builder_state_to_qasm(state)})
            return jsonify({"success": True, "format": "qasm", "content": code})

        circuit = parse_qasm(code, language=data.get('language', 'openqasm3'))
        if circuit is None:
            return jsonify({"success": False, "error": "Parser unavailable"}), 400
        # Bind for export drawing if needed
        if circuit.parameters:
            import math
            circuit = circuit.assign_parameters({p: math.pi / 2.0 for p in circuit.parameters})
        if fmt in ('python', 'qiskit'):
            return jsonify({"success": True, "format": "python", "content": export_qiskit_python(circuit)})
        if fmt in ('latex', 'quantikz', 'tex'):
            return jsonify({"success": True, "format": "latex", "content": export_quantikz(circuit)})
        if fmt == 'svg':
            return jsonify({"success": True, "format": "svg", "content": export_svg(circuit)})
        if fmt in ('text', 'txt', 'ascii'):
            return jsonify({"success": True, "format": "text", "content": export_text(circuit)})
        return jsonify({"success": False, "error": f"Unknown format: {fmt}"}), 400
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


def create_app():
    """Factory for WSGI / pip entry points."""
    return app


def main():
    """CLI entry: ``quantastudio`` or ``python -m`` / ``python app.py``."""
    host = os.environ.get("QUANTAS_HOST", "127.0.0.1")
    port = int(os.environ.get("QUANTAS_PORT", "5010"))
    # Werkzeug debugger OFF by default (RCE risk on shared networks).
    debug = os.environ.get("QUANTAS_DEBUG", "").strip().lower() in ("1", "true", "yes")
    print(f"Quanta Studio listening on http://{host}:{port} (debug={debug})")
    app.run(debug=debug, host=host, port=port, use_reloader=False)


if __name__ == '__main__':
    main()
