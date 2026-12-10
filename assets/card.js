/* إطار صور «شارك» والاستوديو (قرار إبراهيم 11 ديسمبر): الشعار الكامل فوق (الحلقة + منصة العازي + EL3AZY.COM)،
   وتحته عنوان التحدي في الوسط وشارته، وتحت زر واحد فيه الدعوة ورابط الصفحة.
   الاستخدام: await EL3CARD.ready();  EL3CARD.head(x,W,{title,tag});  EL3CARD.foot(x,W,y,cta,url)
   المساحة: الرأس من 48 لين 296 تقريباً (نفس مساحة الرأس القديم)، فالمحتوى تحته ما يتحرك. */
(()=>{
  const F="'Readex Pro',Readex,system-ui,sans-serif",SRC='/assets/brand/logo-h.png';
  let LOGO=null;
  const P=new Promise(ok=>{const i=new Image();i.onload=()=>{LOGO=i;ok(i)};i.onerror=()=>ok(null);i.src=SRC});
  const ready=async()=>{try{await Promise.all([700,600,500].map(w=>document.fonts.load(`${w} 40px 'Readex Pro'`,'منصة 0123')))}catch(e){}return P};
  function rr(x,X,Y,W,H,R){x.beginPath();x.moveTo(X+R,Y);x.arcTo(X+W,Y,X+W,Y+H,R);x.arcTo(X+W,Y+H,X,Y+H,R);x.arcTo(X,Y+H,X,Y,R);x.arcTo(X,Y,X+W,Y,R);x.closePath()}
  function head(x,W,o={}){
    const lw=o.lw||250,lh=LOGO?lw*LOGO.height/LOGO.width:0,y0=o.y||50;
    if(LOGO)x.drawImage(LOGO,(W-lw)/2,y0,lw,lh);
    x.save();x.direction='rtl';x.textAlign='center';x.textBaseline='middle';
    if(o.title){x.fillStyle='#FFF5E5';x.font=`700 ${o.ts||62}px ${F}`;x.fillText(o.title,W/2,y0+lh+42)}
    if(o.tag){x.font=`600 28px ${F}`;const tw=x.measureText(o.tag).width+48,ty=y0+lh+88;
      x.fillStyle='rgba(215,180,101,.14)';rr(x,(W-tw)/2,ty,tw,50,25);x.fill();x.strokeStyle='rgba(215,180,101,.6)';x.lineWidth=2;x.stroke();
      x.fillStyle='#D7B465';x.fillText(o.tag,W/2,ty+26)}
    x.restore();
  }
  function foot(x,W,y,cta,url){
    x.save();x.textBaseline='middle';x.font=`600 30px ${F}`;
    x.direction='rtl';const wc=cta?x.measureText(cta).width:0;
    x.direction='ltr';const wu=x.measureText(url).width,ga=cta?50:0,pw=wc+wu+ga+76,X=(W-pw)/2,h=60;
    rr(x,X,y-h/2,pw,h,h/2);x.fillStyle='rgba(215,180,101,.12)';x.fill();x.strokeStyle='rgba(215,180,101,.6)';x.lineWidth=2;x.stroke();
    x.direction='ltr';x.textAlign='left';x.fillStyle='#F2DDA4';x.font=`700 30px ${F}`;x.fillText(url,X+38,y+2);
    if(cta){x.fillStyle='rgba(215,180,101,.7)';x.textAlign='center';x.fillText('←',X+38+wu+ga/2,y+2);
      x.direction='rtl';x.textAlign='right';x.fillStyle='#FFF5E5';x.font=`600 30px ${F}`;x.fillText(cta,X+pw-38,y+2)}
    x.restore();
  }
  window.EL3CARD={ready,head,foot,rr};
})();
