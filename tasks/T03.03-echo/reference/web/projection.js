 function project(w,h,a){
  // Same orthographic projection, board datum and rotation as the mesh shader.
  const visible=(mode===0||mode===5)&&ex===0&&Math.cos(ang)*Math.cos(lift)>.44;
  $('hotspots').hidden=!visible;if(!visible)return;
  function locate(el,x,y,z,r=0,dy=0){x-=70;y-=54;z-=39;
   let px=w/2+a*(x*Math.cos(ang)-z*Math.sin(ang)),py=h/2-a*(y*Math.cos(lift)-(x*Math.sin(ang)+z*Math.cos(ang))*Math.sin(lift))+dy;
   el.style.left=px+'px';el.style.top=py+'px';
   if(r){el.style.width=el.style.height=Math.max(30,Math.min(a*18,a*r*2))+'px'}
  }
  for(let j=0;j<3;j++){const sw=parts['SW'+(j+1)];locate($('h'+j),19+sw.x,94-sw.y,89.3,7.5)}
  locate($('h3'),124,70,88,7);locate($('btglow'),35,54,88.1);locate($('usbglow'),109,57,88.1);
  $('guide').hidden=mode!==5||zoom>1.5||![2,7,9,10].includes(st.phase);locate($('guide'),70,52,89.3,0,Math.max(49,8*a+34));
 }
 function color(n,c){if(n==='lightpipeD2')return st.lamp?[.1,1,.74]:[.26,.35,.35];if(n==='lightpipeD1')return rig.usb?[1,.6,.14]:[.36,.32,.27];if(n==='button2'&&rig.key===2)return [1,.71,.37];return c}
 function shift(n){return ((rig.key&1)&&(n==='button1'||n==='mark_key1')||(rig.key&2)&&(n==='button2'||n==='play')||(rig.key&4)&&(n==='button3'||n==='mark_key3'))?-.47:0}
