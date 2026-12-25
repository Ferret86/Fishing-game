const { app, BrowserWindow, ipcMain, protocol, net, Menu, session } = require('electron'); const path = require('path'), fs = require('fs'), { pathToFileURL } = require('url');
// The page is served from its own scheme so that module scripts and fetch() behave exactly like on the web.
protocol.registerSchemesAsPrivileged([{ scheme: 'bay', privileges: { standard: true, secure: true, supportFetchAPI: true, stream: true } }]);
app.commandLine.appendSwitch('autoplay-policy', 'no-user-gesture-required'); app.commandLine.appendSwitch('force_high_performance_gpu'); if (!app.requestSingleInstanceLock()) app.quit();
// Steam: put your App ID into steam_appid.txt (development) and install the optional package: npm i steamworks.js
let steam = null; try { const f = path.join(app.isPackaged ? path.dirname(process.execPath) : path.join(__dirname, '..'), 'steam_appid.txt'), id = fs.existsSync(f) ? +fs.readFileSync(f, 'utf8') : undefined; const sw = require('steamworks.js'); steam = id ? sw.init(id) : sw.init(); sw.electronEnableSteamOverlay(); } catch { steam = null; }
const file = () => path.join(app.getPath('userData'), 'save.json'); let win;
ipcMain.on('load', (e) => { let r = null; for (const f of [file(), file() + '.bak']) { try { const j = fs.readFileSync(f, 'utf8'); JSON.parse(j); r = j; break; } catch { /* try the backup */ } } e.returnValue = r; });
ipcMain.on('save', (e, j) => { try { JSON.parse(j); const f = file(); fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f + '.tmp', j); if (fs.existsSync(f)) fs.copyFileSync(f, f + '.bak'); fs.renameSync(f + '.tmp', f); } catch (x) { console.error('save failed', x.message); } e.returnValue = true; });
ipcMain.on('achieve', (_e, id) => { try { if (steam && /^[A-Z_]+$/.test(id)) steam.achievement.activate(id); } catch { /* unknown achievement id */ } });
// playing together in the local network: this copy becomes the meeting point
let relay = null; ipcMain.handle('host', async () => { try { relay ??= await require('../server/relay.cjs').start({ port: 5480, dir: path.join(__dirname, '..', 'dist') }); return { port: relay.port, ips: relay.ips }; } catch (e) { console.error('host failed', e.message); return null; } }); ipcMain.on('unhost', () => { relay?.close(); relay = null; });
ipcMain.on('quit', () => app.quit());
app.whenReady().then(() => {
  { const s = session.defaultSession; s.setSpellCheckerDictionaryDownloadURL('bay://app/none/'); s.setSpellCheckerLanguages([]); s.setSpellCheckerEnabled(false); } /* or Chromium fetches a dictionary from Google at the start; the game contacts nobody unless you play together */
  const root = path.join(__dirname, '..', 'dist'); protocol.handle('bay', (q) => { const p = path.normalize(path.join(root, decodeURIComponent(new URL(q.url).pathname))); if (!p.startsWith(root)) return new Response('', { status: 403 }); return net.fetch(pathToFileURL(p).toString()); });
  Menu.setApplicationMenu(null); win = new BrowserWindow({ width: 1280, height: 800, minWidth: 800, minHeight: 500, fullscreen: !process.argv.includes('--windowed'), backgroundColor: '#f2803a', show: false, icon: path.join(__dirname, 'icon.png'), webPreferences: { preload: path.join(__dirname, 'preload.cjs'), contextIsolation: true, sandbox: true, nodeIntegration: false, spellcheck: false } });
  win.once('ready-to-show', () => win.show()); win.webContents.setWindowOpenHandler(() => ({ action: 'deny' })); win.webContents.on('will-navigate', (e) => e.preventDefault()); win.webContents.on('before-input-event', (_e, i) => { if (i.type === 'keyDown' && (i.key === 'F11' || (i.alt && i.key === 'Enter'))) win.setFullScreen(!win.isFullScreen()); });
  win.loadURL('bay://app/index.html'); if (process.env.BAY_SHOT) setTimeout(async () => { const m = await win.webContents.executeJavaScript('window.desktop.host().then((h)=>JSON.stringify({ready:!!window.READY,desktop:!!window.desktop,host:h&&h.port,save:window.desktop.loadSave()}))'); console.log('SMOKE', m); fs.writeFileSync(process.env.BAY_SHOT, (await win.webContents.capturePage()).toPNG()); app.quit(); }, 15000);
});
app.on('window-all-closed', () => app.quit());
