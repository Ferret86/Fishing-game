const { contextBridge, ipcRenderer: i } = require('electron');
contextBridge.exposeInMainWorld('desktop', { loadSave: () => i.sendSync('load'), writeSave: (j) => i.sendSync('save', String(j)), achieve: (id) => i.send('achieve', String(id)), host: () => i.invoke('host'), unhost: () => i.send('unhost'), quit: () => i.send('quit') });
