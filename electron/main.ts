import { app, BrowserWindow, ipcMain } from 'electron';
import * as path from 'path';
import { fileURLToPath } from 'url';
import { PythonShell } from 'python-shell';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

function createWindow() {
  const win = new BrowserWindow({
    width: 1000,
    height: 700,
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
    },
    title: "Cookie Exporter",
    autoHideMenuBar: true,
  });

  // In development, load from Vite
  if (process.env.VITE_DEV_SERVER_URL) {
    win.loadURL(process.env.VITE_DEV_SERVER_URL);
  } else {
    win.loadFile(path.join(__dirname, '../dist/index.html'));
  }
}

app.whenReady().then(() => {
  createWindow();

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createWindow();
    }
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit();
  }
});

// IPC Handler for Cookie Extraction
ipcMain.handle('extract-cookies', async (event, args) => {
  const { browser, domain } = args;
  
  return new Promise((resolve, reject) => {
    let options = {
      mode: 'json' as const,
      pythonPath: 'python',
      pythonOptions: ['-u'], // get print results in real-time
      scriptPath: path.join(__dirname, '../'),
      args: ['--format', 'json']
    };

    if (browser) options.args.push('--browser', browser);
    if (domain) options.args.push('--domain', domain);

    PythonShell.run('main.py', options).then(results => {
      // results is an array of messages collected during execution
      // The last message should be are collected output if we modify main.py to print JSON
      // Or we can just read the exported file.
      // For the GUI, it's better to modify main.py to have a --json-only flag
      resolve(results);
    }).catch(err => {
      reject(err);
    });
  });
});

// IPC Handler for Browser Detection
ipcMain.handle('detect-browsers', async () => {
  return new Promise((resolve, reject) => {
    let options = {
      mode: 'json' as const,
      pythonPath: 'python',
      scriptPath: path.join(__dirname, '../'),
      args: ['--detect-only'] // I'll add this flag to main.py
    };

    PythonShell.run('main.py', options).then(results => {
      resolve(results[0]);
    }).catch(err => {
      reject(err);
    });
  });
});
