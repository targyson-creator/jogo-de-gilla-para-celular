// Lethal Monke para PC (Windows)
const {app,BrowserWindow,Menu}=require('electron');
Menu.setApplicationMenu(null);
// música e sons tocam direto, sem precisar clicar antes
app.commandLine.appendSwitch('autoplay-policy','no-user-gesture-required');
function abrir(){const w=new BrowserWindow({width:1280,height:720,backgroundColor:'#05090d',title:'Lethal Monke',autoHideMenuBar:true,
  webPreferences:{contextIsolation:true,nodeIntegration:false,sandbox:true,backgroundThrottling:false}});
 w.loadFile('index.html');
 // F11 = tela cheia
 w.webContents.on('before-input-event',(e,i)=>{if(i.type==='keyDown'&&i.key==='F11'){w.setFullScreen(!w.isFullScreen());e.preventDefault()}});
 // links externos não abrem dentro do jogo
 w.webContents.setWindowOpenHandler(()=>({action:'deny'}));w.webContents.on('will-navigate',(e,u)=>{if(!u.startsWith('file:'))e.preventDefault()})}
app.whenReady().then(abrir);app.on('window-all-closed',()=>app.quit());
