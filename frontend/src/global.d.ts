/**
 * Ambient globals for Quanta Studio classic <script> pages.
 * Cross-file APIs hang off window; Monaco comes from the AMD CDN loader.
 *
 * DOM lookups are intentionally typed as `any` so the JS→TS migration can
 * typecheck without rewriting every getElementById call site.
 */

interface Document {
  getElementById(elementId: string): any;
}

interface ParentNode {
  querySelector(selectors: string): any;
  querySelectorAll(selectors: string): any;
}

interface Element {
  closest(selector: string): any;
  dataset: DOMStringMap;
  style: CSSStyleDeclaration;
  hidden: boolean;
}

interface EventTarget {
  closest?(selector: string): any;
  value?: any;
  checked?: any;
  disabled?: any;
  dataset?: DOMStringMap;
  style?: CSSStyleDeclaration;
  files?: FileList;
  select?(): void;
  hidden?: boolean;
}

interface Event {
  detail?: any;
}

interface HTMLElement {
  _circuitViewport?: CircuitViewportApi;
  value?: any;
  checked?: any;
  disabled?: any;
  files?: FileList;
  select?(): void;
}

interface CircuitViewportApi {
  reset(): void;
  destroy(): void;
  getScale?(): number;
  [key: string]: any;
}

interface CircuitViewportOptions {
  target?: any;
  minScale?: number;
  maxScale?: number;
  zoomIntensity?: number;
  [key: string]: any;
}

type QuantaBlochHandlers = any;

interface MonacoEditor {
  getModel(): any;
  getValue(): string;
  setValue(value: string): void;
  updateOptions(options: any): void;
  layout(): void;
  focus(): void;
  onDidChangeModelContent(listener: (event: any) => void): { dispose(): void };
  addCommand(keybinding: number, handler: () => void): string | null;
  getSelection(): any;
  getPosition(): any;
  executeEdits(source: string, edits: any[]): void;
  [key: string]: any;
}

interface MonacoNamespace {
  editor: {
    create(domElement: any, options?: any): MonacoEditor;
    setModelLanguage(model: any, languageId: string): void;
    defineTheme(name: string, theme: any): void;
    setTheme(name: string): void;
    getModelMarkers(filter?: any): any[];
    onDidChangeMarkers(listener: () => void): { dispose(): void };
    [key: string]: any;
  };
  languages: {
    register(language: { id: string }): void;
    getLanguages(): Array<{ id: string }>;
    setMonarchTokensProvider(languageId: string, provider: any): void;
    registerCompletionItemProvider(languageId: string, provider: any): { dispose(): void };
    CompletionItemKind: Record<string, number>;
    CompletionItemInsertTextRule: Record<string, number>;
    [key: string]: any;
  };
  KeyMod: { CtrlCmd: number; Shift: number; Alt: number; WinCtrl: number; [key: string]: number };
  KeyCode: Record<string, number>;
  MarkerSeverity: { Error: number; Warning: number; Info: number; Hint: number; [key: string]: number };
  Range: new (
    startLineNumber: number,
    startColumn: number,
    endLineNumber: number,
    endColumn: number
  ) => any;
  [key: string]: any;
}

interface RequireConfig {
  paths?: Record<string, string>;
  [key: string]: any;
}

interface RequireFunction {
  (modules: string[], callback: (...args: any[]) => void): void;
  config(config: RequireConfig): void;
}

declare const monaco: MonacoNamespace;
declare const require: RequireFunction;

declare function enableCircuitViewport(
  container: any,
  options?: CircuitViewportOptions
): CircuitViewportApi | null | undefined;

declare function setupQuantaIntelliSense(monacoApi: any): void;
declare function setupQuantaSnippets(monacoApi: any): void;
declare function setupQuantaDocAutoGenerate(editor: any): void;
declare function setupQuantaSymbolConvert(editor: any): void;
declare function setupQuantaDocCacheInvalidation(editor: any): void;
declare function populateQuantaFunctionBrowser(
  selectEl?: any,
  listEl?: any,
  source?: any
): any;
declare function invalidateQuantaFunctionCache(): void;
declare function invalidateQuantaDocCache(): void;
declare function setupBlochHandlers(): any;
declare function setupDebugVisualizers(debugOutputEl?: any, blochHandlers?: any): any;
declare function updateDebugOutput(payload?: any): void;
declare function updateGatePaletteTheme(isDark?: any): void;
declare function applyCircuitPageTheme(isDark?: any): void;
declare function updateMonacoEditorTheme(isDark?: any): void;
declare function switchRightTab(tab?: any): void;
declare function displayResults(data?: any): void;
declare function drawHistogram(counts?: any, shots?: any): void;
declare function normalizeLineEndings(text?: any): any;

interface Window {
  monaco?: MonacoNamespace;
  monacoEditor?: any;
  circuitBuilderMonacoEditor?: any;
  enableCircuitViewport?: typeof enableCircuitViewport;
  setupQuantaIntelliSense?: typeof setupQuantaIntelliSense;
  setupQuantaSnippets?: typeof setupQuantaSnippets;
  setupQuantaDocAutoGenerate?: typeof setupQuantaDocAutoGenerate;
  setupQuantaSymbolConvert?: typeof setupQuantaSymbolConvert;
  setupQuantaDocCacheInvalidation?: typeof setupQuantaDocCacheInvalidation;
  populateQuantaFunctionBrowser?: typeof populateQuantaFunctionBrowser;
  invalidateQuantaFunctionCache?: typeof invalidateQuantaFunctionCache;
  invalidateQuantaDocCache?: typeof invalidateQuantaDocCache;
  setupBlochHandlers?: typeof setupBlochHandlers;
  setupDebugVisualizers?: typeof setupDebugVisualizers;
  updateDebugOutput?: typeof updateDebugOutput;
  updateDebugOutputWithBloch?: typeof updateDebugOutput;
  updateGatePaletteTheme?: typeof updateGatePaletteTheme;
  ideToast?: (message: string, type?: string, timeout?: number) => void;
  ideLog?: (message: string, type?: string) => void;
  ideAnalyze?: (...args: any[]) => any;
  ideRefreshStatus?: (...args: any[]) => any;
  ideOpenPalette?: (...args: any[]) => any;
  ideSaveAs?: (...args: any[]) => any;
  loadExampleIntoEditor?: (...args: any[]) => any;
  saveFile?: (...args: any[]) => any;
  getCurrentOpenFilename?: (...args: any[]) => any;
  setCurrentOpenFilename?: (...args: any[]) => any;
  updateQuantaUI?: (...args: any[]) => any;
  updateCircuitDiagram?: (...args: any[]) => any;
  runSimulation?: (...args: any[]) => any;
  runDebug?: (...args: any[]) => any;
  toggleTheme?: (...args: any[]) => any;
  toggleSidebar?: (...args: any[]) => any;
  switchRightTab?: (...args: any[]) => any;
  circuitUpdateTimeout?: any;
  draggedExistingGate?: any;
  draggedComponent?: any;
  dragOffsetX?: any;
  dragOffsetY?: any;
  dragGateX?: any;
  dragGateY?: any;
  dragControlX?: any;
  dragControlY?: any;
  dragTargetX?: any;
  dragTargetY?: any;
  _quantaSymbolConverting?: boolean;
  _quantaDocGenerating?: boolean;
  [key: string]: any;
}
