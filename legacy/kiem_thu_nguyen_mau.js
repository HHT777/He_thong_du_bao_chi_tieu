const fs=require('fs');const h=fs.readFileSync('/mnt/user-data/outputs/nguyen-mau-ngan-sach.html','utf8');
const js=h.split('<script>')[1].split('</script>')[0];
const els={};global.document={getElementById:i=>els[i]||(els[i]={value:'',innerHTML:''})};global.localStorage={_d:{},getItem(k){return this._d[k]||null},setItem(k,v){this._d[k]=v},removeItem(k){delete this._d[k]}};
const api=new Function(js+';return {get S(){return S},doLimit,doTx,forceTx,step,toMark,decide,closeP,okTx,delTx,cum,real,cur,reset,addTx}')();
let ok=0,bad=0;const t=(n,c)=>{c?ok++:(bad++,console.log('FAIL',n))};
els.lim={value:'10000000'};api.doLimit();t('đặt hạn mức v1',api.S.limits.length===1&&api.S.tx.length>0);
els.td={value:'1'};els.ta={value:'-5'};els.tc={value:'Đi lại'};api.doTx();t('từ chối số tiền âm',/lớn hơn 0/.test(api.S.msg));
els.td={value:'5'};els.ta={value:'1000'};api.doTx();t('từ chối ngày tương lai',/tương lai/.test(api.S.msg));
els.td={value:'1'};els.ta={value:'123000'};api.doTx();els.ta={value:'123000'};api.doTx();t('nghi trùng',api.S.pend&&api.S.pend.amount===123000);api.forceTx();t('vẫn ghi',api.S.tx.filter(x=>x.amount===123000).length===2);
api.toMark();t('đến ngày 10 có dự báo',api.S.day===10&&api.S.fc.length===1&&api.S.fc[0].day===10);
const n10=api.cum(10);t('dự báo = lũy kế/d*30',Math.abs(api.S.fc[0].value-n10/10*30)<1);
let guard=0;while(api.S.day<30&&guard++<10)api.toMark();t('đến ngày 30',api.S.day===30&&api.S.fc.length===4);
t('tối đa 1 cảnh báo mở',api.S.al.filter(a=>a.st==='mở'||a.st==='hoãn').length<=1);
if(api.S.al.length){const a=api.S.al[0];els['ch'+a.id]={value:'bác bỏ'};els['ac'+a.id]={value:'giữ nguyên'};els['rs'+a.id]={value:''};els['nl'+a.id]={value:''};api.decide(a.id);t('bác bỏ cần lý do',a.st!=='đã xử lý'&&/lý do/.test(api.S.msg));
els['rs'+a.id]={value:'chi đột xuất'};api.decide(a.id);t('bác bỏ có lý do',a.st==='đã xử lý'&&api.S.dec.length===1);}
api.closeP();const r=api.S.res;t('đóng kỳ có kết quả',r&&api.S.closed&&r.rows.length===api.S.al.length);
t('kết quả khớp tổng',Math.abs(r.t-api.real(30))<1&&r.v===(r.t>r.lim));
console.log('kỳ vượt:',r.v,'ngày vượt:',r.fd,'cảnh báo:',api.S.al.length,'bỏ sót:',r.miss,'rows:',JSON.stringify(r.rows));
const before=api.S.tx.length;els.ta={value:'1000'};els.td={value:'1'};api.doTx();t('khóa sau đóng kỳ',api.S.tx.length===before);
// điều chỉnh hạn mức tạo phiên bản
api.reset();els.lim={value:'10000000'};api.doLimit();let g2=0;while(api.S.al.length===0&&api.S.day<30&&g2++<10)api.toMark();
if(api.S.al.length){const a=api.S.al[0];els['ch'+a.id]={value:'xác nhận'};els['ac'+a.id]={value:'điều chỉnh hạn mức'};els['rs'+a.id]={value:''};els['nl'+a.id]={value:'0'};api.decide(a.id);t('điều chỉnh cần hạn mức mới',a.st==='mở');els['nl'+a.id]={value:'13000000'};api.decide(a.id);t('tạo phiên bản hạn mức v2',api.S.limits.length===2&&api.cur().amount===13000000&&a.st==='đã xử lý');}
else console.log('không có cảnh báo trong kịch bản 2');
console.log('PASS',ok,'FAIL',bad);
