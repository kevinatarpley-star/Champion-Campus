// A single locally drawn atlas shared by every car and the offline exporter.
// Dimensions in pixels. Leave gutters around each island for the mip chain.
export function vehicleSurfaces(T) {
  const tile=document.createElement('canvas');
  tile.width=tile.height=1024;
  const c=tile.getContext('2d');
  c.fillStyle='#fff';c.fillRect(0,0,1024,1024);
  const tau=2*Math.PI;
  function circle(x,y,r,fill,width=0){
    c.beginPath();c.arc(x,y,r,0,tau);
    if(width){c.strokeStyle=fill;c.lineWidth=width;c.stroke()}
    else{c.fillStyle=fill;c.fill()}
  }
  // Circumferential channels and offset sipes. Endpoints match at the seam.
  c.fillStyle='#25272a';c.fillRect(0,0,1024,250);
  for(let row=0;row<6;row++){
    const y=5+row*40;
    c.fillStyle='#0c0f11';c.fillRect(0,y,1024,5);
    c.fillStyle='#43464a';c.fillRect(0,y+5,1024,1.6);
    for(let j=-2;j<=65;j++){
      const x=16*j+(row%2)*8, slope=row<3?1:-1;
      for(const [dx,col,width] of [[2,'#3d4043',2],[0,'#080a0c',3],[8,'#111517',1.3]]){
        c.beginPath();c.moveTo(x+dx,y+5);c.lineTo(x+dx+slope*6,y+19);
        c.lineTo(x+dx+slope*4,y+25);c.lineTo(x+dx+slope*11,y+40);
        c.lineWidth=width;c.strokeStyle=col;c.stroke();
      }
    }
  }
  // Raised mold rings and lettering on the tire sidewall.
  c.save();c.translate(256,512);
  circle(0,0,255,'#1c1e21');
  for(const rad of [155,160,163,193,222,225,231,239]){
    circle(0,0,rad,'#090c0e',2);circle(0,0,rad+1.8,'#383a3e',1.6)
  }
  for(let i=0;i<156;i++){
    c.rotate(tau/156);c.fillStyle='#111416';c.fillRect(-1,229,2,i%3?7:12)
  }
  c.font='bold 16px sans-serif';c.textAlign='center';c.textBaseline='middle';
  for(const [words,angle] of [['C H A M P I O N',0],['T O U R I N G   G T',Math.PI],['R A D I A L',tau*.25],['T U B E L E S S',-tau*.25]]){
    for(let i=0;i<words.length;i++){
      c.save();c.rotate(angle+(i-(words.length-1)*.5)*.057);
      c.fillStyle='#0d0e12';c.fillText(words[i],1,-205);
      c.fillStyle='#585a5d';c.fillText(words[i],0,-207);c.restore()
    }
  }
  c.restore();
  // Domed sealed beams. Broad reflected bands behind the ribbed diffuser.
  c.save();c.translate(768,512);circle(0,0,254,'#273039');
  c.clip();
  const bowl=c.createLinearGradient(0,-250,0,250);
  for(const [at,col] of [[0,'#495361'],[.13,'#d8e7f6'],[.29,'#8292a2'],[.39,'#d5dee4'],[.48,'#454f59'],[.55,'#23282e'],[.63,'#949998'],[.85,'#f1ede3'],[1,'#7d8893']])bowl.addColorStop(at,col);
  c.fillStyle=bowl;c.fillRect(-256,-256,512,512);
  for(let i=0;i<96;i++){
    c.rotate(tau/96);c.fillStyle=i%3?'#13233438':'#ffffff57';
    c.fillRect(-3,50,5,187)
  }
  for(const r of [42,50,128,177,215,224,235,244]){
    circle(0,0,r,'#18253494',5);circle(0,0,r+3,'#ffffffe3',3)
  }
  for(let i=-17;i<18;i++){
    let x=i*14;
    c.fillStyle='#15233175';c.fillRect(x,-245,4,490);
    c.fillStyle='#ffffff8c';c.fillRect(x+4,-245,3,490)
  }
  for(let i=-7;i<=7;i++){
    c.fillStyle='#0a1c3080';c.fillRect(-250,i*31,500,3);
    c.fillStyle='#ffffff8c';c.fillRect(-250,i*31+4,500,2);
  }
  circle(0,0,34,'#313c45');circle(0,0,26,'#f7e2ba');circle(0,-3,14,'#fffaf1');
  c.restore();
  // Display plates use the campus mark instead of a state registration.
  c.textAlign='center';c.textBaseline='middle';
  ['CU  67','CU  57','CU  64','CU  52'].forEach((letters,i)=>{
    const x=256*i;
    c.fillStyle='#0c1923';c.fillRect(x,776,256,122);
    c.strokeStyle='#c5c8cb';c.lineWidth=2;c.strokeRect(x+6,781,244,111);
    c.fillStyle='white';c.font='bold 58px sans-serif';c.fillText(letters,x+128,847,211);
    c.font='bold 13px sans-serif';c.fillText('CHAMPION UNIVERSITY',x+128,797,182);
    for(const u of [25,231])for(const v of [795,879])circle(x+u,v,4,'#899198')
    c.fillStyle='#be202e';c.fillRect(x+60,879,136,4);
  });
  const map=new T.CanvasTexture(tile);
  map.colorSpace=T.SRGBColorSpace;map.anisotropy=4;
  return map;
}
