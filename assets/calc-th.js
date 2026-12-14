/* Ship Your Cart Thailand: instant shipping price calculator. Mounts on #syc-calc.
   Prices come from assets/rates.js (made by tools/rates_from_xlsx.py from the price lists). */
(function(){
  var root=document.getElementById('syc-calc'),R=window.SYC_RATES;if(!root||!R)return;
  var C=window.SYC||{},L=C.lang||'en',FEE=+C.fee||0,WA=C.wa||'';
  var T={
    en:{to:'Ship to',kg:'Weight (kg)',dims:'Box size (optional, cm)',l:'Length',w:'Width',h:'Height',go:'Check price',charge:'Chargeable weight',
        ship:'Express shipping, door to door',fee:'Service fee per shipment',tot:'Total',days:'About {d} working days',ask:'Ask us',
        none:'No instant price for this country or weight. Ask us on WhatsApp and we will quote you.',wa:'Ask on WhatsApp',book:'Book this shipment on WhatsApp',
        msg:'Hi Ship Your Cart Thailand, I want to ship {kg} kg to {c}.',
        note:'Duties and taxes at the destination are paid by the receiver. Remote areas and special items (batteries, perfume, liquids) cost extra. The final price uses the packed weight we measure.'},
    ar:{to:'الشحن إلى',kg:'الوزن (كجم)',dims:'مقاس الصندوق (اختياري، سم)',l:'الطول',w:'العرض',h:'الارتفاع',go:'احسب السعر',charge:'الوزن المحتسب',
        ship:'شحن سريع من الباب إلى الباب',fee:'رسوم الخدمة لكل شحنة',tot:'الإجمالي',days:'حوالي {d} أيام عمل',ask:'اسألنا',
        none:'لا يوجد سعر فوري لهذه الدولة أو هذا الوزن. راسلنا على الواتساب ونعطيك السعر.',wa:'اسأل على الواتساب',book:'احجز الشحنة على الواتساب',
        msg:'مرحبا Ship Your Cart تايلاند، أريد شحن {kg} كجم إلى {c}.',
        note:'الرسوم والضرائب في بلد الوصول يدفعها المستلم. المناطق النائية والمواد الخاصة (البطاريات والعطور والسوائل) عليها رسوم إضافية. السعر النهائي حسب وزن الصندوق بعد التغليف.'},
    th:{to:'ส่งไปที่',kg:'น้ำหนัก (กก.)',dims:'ขนาดกล่อง (ไม่บังคับ, ซม.)',l:'ยาว',w:'กว้าง',h:'สูง',go:'เช็คราคา',charge:'น้ำหนักที่คิดค่าส่ง',
        ship:'ส่งด่วนถึงหน้าบ้าน',fee:'ค่าบริการต่อการส่ง',tot:'รวม',days:'ประมาณ {d} วันทำการ',ask:'สอบถาม',
        none:'ยังไม่มีราคาทันทีสำหรับประเทศหรือน้ำหนักนี้ ทักเราทาง WhatsApp แล้วเราจะเสนอราคาให้',wa:'ถามทาง WhatsApp',book:'จองการส่งนี้ทาง WhatsApp',
        msg:'สวัสดี Ship Your Cart Thailand ต้องการส่ง {kg} กก. ไป {c}',
        note:'ภาษีที่ปลายทางผู้รับเป็นผู้ชำระ พื้นที่ห่างไกลและสินค้าพิเศษ (แบตเตอรี่ น้ำหอม ของเหลว) มีค่าใช้จ่ายเพิ่ม ราคาสุดท้ายตามน้ำหนักกล่องที่เราชั่งจริง'}
  }[L]||{};
  function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
  var dn=null;try{dn=new Intl.DisplayNames([L],{type:'region'})}catch(e){}
  function cname(cc){try{return dn?dn.of(cc):R.cc[cc][2]}catch(e){return R.cc[cc][2]}}
  function thb(n){return '฿'+Number(n).toLocaleString('en-US')}
  function waHref(text){return WA?'https://wa.me/'+WA+'?text='+encodeURIComponent(text):(C.prefix||'')+'/contact/'}
  var TOP=['SA','AE','OM','KW','QA','BH','IQ','EG','JO','YE'];
  var all=Object.keys(R.cc),top=TOP.filter(function(c){return R.cc[c]}),rest=all.filter(function(c){return top.indexOf(c)<0}).sort(function(a,b){return cname(a).localeCompare(cname(b),L)});
  var opts=top.concat(rest).map(function(c){return '<option value="'+c+'">'+esc(cname(c))+'</option>'}).join('');
  root.innerHTML='<form class="cl-form" novalidate>'+
    '<div class="cl-row"><label class="cl-f"><span>'+T.to+'</span><select class="ac-i" name="cc" id="cl-cc">'+opts+'</select></label>'+
    '<label class="cl-f cl-kg"><span>'+T.kg+'</span><input class="ac-i" name="kg" id="cl-kg" type="number" inputmode="decimal" min="0.1" step="0.1" value="1" dir="ltr"></label></div>'+
    '<details class="cl-dims"><summary>'+T.dims+'</summary><div class="cl-row cl-3">'+
    ['l','w','h'].map(function(k){return '<label class="cl-f"><span>'+T[k]+'</span><input class="ac-i" name="'+k+'" id="cl-'+k+'" type="number" inputmode="decimal" min="0" step="1" dir="ltr"></label>'}).join('')+'</div></details>'+
    '<button class="syc-btn" type="submit">'+T.go+'</button></form><div class="cl-out" aria-live="polite"></div>';
  var f=root.querySelector('form'),out=root.querySelector('.cl-out'),t=null;
  function run(){
    var v=function(n){return parseFloat(f.elements[n].value)||0};
    var kg=v('kg'),vol=(v('l')&&v('w')&&v('h'))?v('l')*v('w')*v('h')/5000:0,ch=Math.max(kg,vol);
    if(!(ch>0)){out.innerHTML='';return}
    var bw=Math.ceil(ch*2)/2,c=f.elements.cc.value,z=R.cc[c],i=R.w.indexOf(bw),price=(z&&z[0]&&i>-1)?R.cols[z[0]][i]:null;
    var h='<p class="cl-ch">'+T.charge+': <b dir="ltr">'+bw+' kg</b></p>';
    var msg=T.msg.replace('{kg}',bw).replace('{c}',cname(c));
    if(!price||!/^\d/.test(z[1])){h+='<p class="ac-muted">'+T.none+'</p><a class="ac-wa" href="'+esc(waHref(msg))+'" target="_blank" rel="noopener">'+T.wa+'</a>';out.innerHTML=h;return}
    var days=z[1].match(/^\d+/)[0];
    h+='<div class="cl-list"><div class="cl-item best"><div><b>'+T.ship+'</b><div class="cl-tr">'+esc(T.days.replace('{d}',days))+'</div></div><div class="cl-p" dir="ltr">'+thb(price)+'</div></div></div>';
    if(FEE)h+='<div class="th-fee"><span>'+T.fee+'</span><span dir="ltr">'+thb(FEE)+'</span></div><div class="th-tot"><span>'+T.tot+'</span><span dir="ltr">'+thb(price+FEE)+'</span></div>';
    h+='<p class="ac-muted cl-note">'+T.note+'</p><a class="ac-wa" href="'+esc(waHref(msg))+'" target="_blank" rel="noopener">'+T.book+'</a>';
    out.innerHTML=h}
  f.onsubmit=function(e){e.preventDefault();run()};
  f.oninput=function(){clearTimeout(t);t=setTimeout(run,300)};
  run();
})();
