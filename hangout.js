// Social spaces on opposite sides of the circular gallery.
export function hangout({T,scene,box,mat,cyl,mesh,texture,label,shadow,block}){
 const pi=Math.PI,navy=mat(0x0b1c29,.43,.22),wood=mat(0x874828,.58,.08),leather=mat(0x733622,.68,.04),
       brass=mat(0xb28148,.35,.68),chrome=mat(0xb3b5b9,.23,.86),dark=mat(0x131c24,.49,.35),
       white=mat(0xe7e5d9,.35,.2),red=mat(0xb51825,.32,.38),strip=new T.MeshBasicMaterial({color:0xffdaa0});
 const bar=new T.Group();scene.add(bar);bar.rotation.y=pi/2;bar.position.set(-13.29,0,3.47);
 block(bar,0,0,4.74,2.16);shadow(bar,0,0,7.2,4.9,.66,.017);
 box(bar,0,1.32,-.91,4.83,2.64,.25,navy);
 for(let j=-22;j<=22;j++)box(bar,j*.106,1.33,-.761,.061,2.64,.081,wood);
 box(bar,0,1.838,-.71,3.38,.474,.13,navy);
 label(bar,'P I T   L A N E    /    C O F F E E',0,1.846,-.632,2.975,.211);
 box(bar,0,2.68,.19,5.03,.136,2.54,navy);
 box(bar,0,2.604,1.362,5.01,.032,.073,strip);
 box(bar,0,2.699,1.47,5.03,.068,.04,brass);
 for(const sign of [-1,1]){
   box(bar,sign*2.326,1.4,.95,.083,2.47,.096,brass);
   for(let j=0;j<2;j++){
     let y=1.42+j*.577;
     box(bar,sign*2.03,y,-.615,.582,.044,.334,navy);
     for(let k=0;k<3;k++)cyl(bar,sign*(1.842+k*.159),y+.126,-.554,.051,.063,.197,k===1?white:dark)
   }
 }
 box(bar,0,.526,.83,4.84,1.05,.75,navy);box(bar,0,1.091,.83,4.89,.084,.807,stone());
 for(let j=-23;j<=23;j++)box(bar,j*.099,.55,1.22,.041,.913,.054,wood);
 box(bar,0,.104,1.24,4.784,.027,.01,strip);
 box(bar,0,.88,-.554,4.58,.093,.432,dark);
 box(bar,-.78,1.182,-.42,.88,.551,.51,chrome);
 box(bar,-.78,1.313,-.14,.898,.23,.081,red);
 for(let j=0;j<3;j++){
   let x=-1+j*.213;
   cyl(bar,x,1.151,-.125,.043,.027,.094,chrome);
   cyl(bar,x,1.005,-.13,.065,.047,.109,white);
   cyl(bar,x,1.312,-.093,.026,.026,.041,strip).rotation.x=pi/2
 }
 for(let j=0;j<6;j++){
   let x=.43+j*.178;cyl(bar,x,1.028,-.41,.056,.057,.202,white);
   cyl(bar,x,1.148,-.41,.052,.054,.04,brass)
 }
 const shade=new T.ConeGeometry(.194,.18,24);
 for(const x of [-1.61,-.54,.54,1.61]){
   cyl(bar,x,2.35,.782,.009,.009,.56,dark,8);
   mesh(bar,shade,brass,x,2.014,.782);cyl(bar,x,1.919,.782,.145,.146,.015,strip);
   cyl(bar,x,.368,1.808,.047,.071,.69,brass);cyl(bar,x,.062,1.808,.213,.26,.074,dark);
   cyl(bar,x,.727,1.808,.248,.25,.11,leather);cyl(bar,x,.665,1.808,.246,.242,.027,brass);
   shadow(bar,x,1.808,1.06,1.06,.49,.017);block(bar,x,1.808,.42,.42);
   cyl(bar,x,1.2,1,.053,.04,.128,white);cyl(bar,x,1.267,1,.055,.055,.015,navy)
 }
 function stone(){return mat(0x343536,.31,.28)}
 const pool=new T.Group();pool.rotation.y=-pi/2;pool.position.set(12.84,0,-3.5);scene.add(pool);
 block(pool,0,0,2.94,1.644);shadow(pool,0,0,5.48,3.684,.68,.017);
 box(pool,0,.551,0,2.83,.33,1.528,wood);
 box(pool,0,.729,0,2.952,.065,1.668,brass);
 box(pool,0,.771,0,2.927,.032,1.66,mat(0x075744,.95,0));
 for(let s of [-1,1]){
   box(pool,0,.806,.776*s,2.942,.066,.121,leather);
   box(pool,1.403*s,.806,0,.126,.066,1.666,leather);
   for(let j of [-1,0,1])cyl(pool,1.384*j,.843,.742*s,.066,.066,.014,dark);
   for(let m of [-1,1]){
     cyl(pool,1.16*m,.23,s*.594,.123,.075,.452,wood);
     cyl(pool,1.16*m,.067,s*.594,.108,.11,.109,brass);
   }
   cyl(pool,.77*s,5.017,0,.009,.009,5.274,steel(),8)
 }
 function steel(){return mat(0x171717,.38,.66)}
 const ball=new T.SphereGeometry(.034,14,9);
 let colors=[0xffbb00,0x251353,0x2666c8,0xa33225,0xeeeeee,0x131313,0x7c182b,0xbc5541,0xf2edca,0xecf4ed];
 for(let n=0,j=0;n<4;n++)for(let k=0;k<=n;k++,j++)mesh(pool,ball,mat(colors[j],.21),.48+.062*n,.822,(k-n/2)*.071);
 mesh(pool,ball,white,-.74,.822,.12);
 const cue=cyl(pool,-.338,.835,-.423,.008,.018,1.411,wood);
 cue.rotation.z=pi/2;cue.rotation.y=.17;
 box(pool,0,2.39,0,2.265,.165,.342,navy);box(pool,0,2.309,0,2.189,.033,.312,strip)
}
