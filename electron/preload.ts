import { contextBridge, ipcRenderer } from 'electron';

contextBridge.exposeInMainWorld('electronAPI', {
  extractCookies: (args: any) => ipcRenderer.invoke('extract-cookies', args),
  detectBrowsers: () => ipcRenderer.invoke('detect-browsers'),
});
