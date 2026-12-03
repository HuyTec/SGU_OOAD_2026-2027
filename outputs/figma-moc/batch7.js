
const F={"pageId":"0:1","components":{"primary":"2:39","secondary":"2:41","danger":"2:43","ghost":"2:45","input":"2:47","select":"2:51","success":"2:56","pending":"2:58","cancelled":"2:60","neutral":"2:62","notice":"2:64","error":"2:66","empty":"2:68","row":"2:71","tablehead":"2:84","nav":"2:97","navActive":"2:99","header":"2:101","sidebar0":"2:108","sidebar1":"2:128","sidebar2":"2:148","sidebar3":"2:168","sidebar4":"2:188","sidebar5":"2:208","sidebar6":"2:228","dialog":"2:248"},"variables":{"brand":"VariableID:2:16","dark":"VariableID:2:17","ink":"VariableID:2:18","muted":"VariableID:2:19","bg":"VariableID:2:20","white":"VariableID:2:21","border":"VariableID:2:22","soft":"VariableID:2:23","danger":"VariableID:2:24","dangerSoft":"VariableID:2:25","warning":"VariableID:2:26","warningSoft":"VariableID:2:27"},"spacing":{"8":"VariableID:2:28","12":"VariableID:2:29","16":"VariableID:2:30","24":"VariableID:2:31","32":"VariableID:2:32"},"radius":"VariableID:2:33","styles":{"body":"S:bf95d4fede7b176161f523509831ec2468ba4b95,","label":"S:2f3c325f07349dda6bb781ebab0664d665713563,","heading":"S:afcec53ffaf59ad51a62705d950060036df7ff2d,","caption":"S:ffe4528e02e43332d063b2bbc8dba65524879e0a,","section":"S:7e2dd700a6e42ae2597addfa78a5acbf398b665d,"}};
const page=await figma.getNodeByIdAsync(F.pageId);if(!page||page.type!=='PAGE')throw Error('Page missing');await figma.setCurrentPageAsync(page);
const C=F.components,V=Object.fromEntries(Object.entries(F.variables).map(([k,v])=>[k,$fig.getVar(v)])),S=Object.fromEntries(Object.entries(F.spacing).map(([k,v])=>[k,$fig.getVar(v)])),R=$fig.getVar(F.radius),T=Object.fromEntries(Object.entries(F.styles).map(([k,v])=>[k,$fig.getStyle(v)]));
const made={},links=[];
function text(s,kind='body',color='ink',opts={}){return $fig.text({characters:String(s),textStyle:T[kind],fills:[{type:'SOLID',color:V[color]}],...opts});}
function box(name,children,opts={}){return $fig.autoLayout({name,layoutMode:'VERTICAL',layoutSizingHorizontal:'HUG',layoutSizingVertical:'HUG',itemSpacing:S[16],fills:[],...opts},children);}
function row(children,opts={}){return box('Row',children,{layoutMode:'HORIZONTAL',counterAxisAlignItems:'CENTER',...opts});}
function panel(name,children,opts={}){return box(name,children,{width:1176,layoutSizingHorizontal:'FIXED',paddingTop:S[24],paddingBottom:S[24],paddingLeft:S[24],paddingRight:S[24],cornerRadius:R,fills:[{type:'SOLID',color:V.white}],...opts});}
function link(p,to){if(to)links.push({p,to});return p;}
function button(label,to,kind='primary',w=164){return link($fig.instance(C[kind],{name:'Action:'+label,props:{Label:label},width:w}),to);}
function input(label,value='Nhập dữ liệu',w=552,to){return link($fig.instance(C.input,{name:label,props:{Label:label,Value:value},width:w}),to);}
function select(label,value='Tất cả',w=248,to){return link($fig.instance(C.select,{name:label,props:{Label:label,Value:value},width:w}),to);}
function notice(message,error=false){return $fig.instance(C[error?'error':'notice'],{name:error?'Lỗi':'Thông báo',props:{Message:message},width:1128});}
function badge(label,kind='pending'){return $fig.instance(C[kind],{name:'Status:'+label,props:{Label:label}});}
function actions(items){return row(items,{width:1128,layoutSizingHorizontal:'FIXED',primaryAxisAlignItems:'MAX',paddingTop:S[8]});}
function table(headers,rows,targets=[]){return box('Bảng dữ liệu',[
$fig.instance(C.tablehead,{props:Object.fromEntries(headers.map((v,i)=>['C'+(i+1),v]))}),
...rows.map((values,j)=>link($fig.instance(C.row,{name:'Dòng '+(j+1),props:Object.fromEntries(values.map((v,i)=>['C'+(i+1),String(v)]))}),targets[j])),
row([text(rows.length+' kết quả','caption','muted'),text('Trang 1 / 1','caption','muted')],{width:1128,primaryAxisAlignItems:'SPACE_BETWEEN',paddingTop:S[12]})
],{itemSpacing:0});}
function empty(title,desc){return $fig.instance(C.empty,{props:{Title:title,Description:desc}});}
const names=['Sản phẩm','Khách hàng','Nhân viên','Nhập hàng','Bán hàng và đơn hàng','Tồn kho','Thống kê và báo cáo'];
function screen(key,title,active,children,x,y,subtitle='Cửa hàng cây cảnh Mộc',w=1440,h=900){const root=box(key,[
row([text('mộc.   /   Hệ thống quản lý cửa hàng cây cảnh','caption','muted'),text('—     □     ×','caption','muted')],{name:'Thanh tiêu đề desktop',width:w,height:32,layoutSizingHorizontal:'FIXED',layoutSizingVertical:'FIXED',primaryAxisAlignItems:'SPACE_BETWEEN',paddingLeft:S[16],paddingRight:S[16],fills:[{type:'SOLID',color:V.bg}]}),
row([$fig.instance(C['sidebar'+active],{height:h-32}),box('Workspace',[
$fig.instance(C.header,{props:{Title:title,Subtitle:subtitle},width:w-216}),
box('Content',children,{width:w-216,height:h-116,layoutSizingHorizontal:'FIXED',layoutSizingVertical:'FIXED',paddingTop:S[24],paddingBottom:S[24],paddingLeft:S[24],paddingRight:S[24],itemSpacing:S[16],clipsContent:true,overflowDirection:'VERTICAL',fills:[{type:'SOLID',color:V.bg}]})
],{width:w-216,height:h-32,layoutSizingHorizontal:'FIXED',layoutSizingVertical:'FIXED',itemSpacing:0})],{width:w,height:h-32,layoutSizingHorizontal:'FIXED',layoutSizingVertical:'FIXED',itemSpacing:0,counterAxisAlignItems:'MIN'})
],{width:w,height:h,layoutSizingHorizontal:'FIXED',layoutSizingVertical:'FIXED',itemSpacing:0,x,y,clipsContent:true,fills:[{type:'SOLID',color:V.bg}]});made[key]=root;return root;}
function form(key,title,active,fields,save,cancel,x,y,extra=[]){return screen(key,title,active,[panel('Biểu mẫu',[
...extra,...Array.from({length:Math.ceil(fields.length/2)},(_,i)=>row(fields.slice(i*2,i*2+2).map(([l,v])=>input(l,v,552)),{itemSpacing:S[24]})),
actions([button('Hủy',cancel,'secondary'),button('Lưu',save)])
])],x,y);}
function confirm(key,title,message,active,yes,no,x,y,destructive=false,extra=[]){return screen(key,title,active,[
box('Vùng hộp thoại',[panel('Xác nhận',[
text(title,'section'),text(message,'body','muted',{width:640,textAutoResize:'HEIGHT'}),...extra,
row([button('Hủy',no,'secondary'),button(destructive?'Xác nhận hủy':'Xác nhận',yes,destructive?'danger':'primary')],{width:640,primaryAxisAlignItems:'MAX',itemSpacing:S[12]})
],{width:704,itemSpacing:S[24]})],{width:1176,height:650,layoutSizingHorizontal:'FIXED',layoutSizingVertical:'FIXED',counterAxisAlignItems:'CENTER',primaryAxisAlignItems:'CENTER'})
],x,y);}
async function finish(){await $fig.done();return {frames:Object.fromEntries(Object.entries(made).map(([k,n])=>[k,n.node.id])),links:links.map(({p,to})=>({from:p.node.id,to})),evidence:Object.entries(made).map(([k,n])=>({name:k,id:n.node.id,width:n.node.width,height:n.node.height}))};}

const roles={"headerEmployee":"6:2799","sidebars":{"0":"6:2806","1":"6:2818","3":"6:2830","4":"6:2842"},"productCard":"6:2854"};
screen('UC6.3_SauThanhToan_QuanLy','Đơn hàng',4,[notice('DH001 đã thanh toán.'),panel('Danh sách',[table(['Mã đơn','Khách hàng','Ngày lập','Tổng tiền','Trạng thái','Thao tác'],[['DH001','Nguyễn Minh Anh','03/12/2026','390.000 ₫','Đã thanh toán','Xem chi tiết']],['UC6.3_DaThanhToan_QuanLy'])])],0,29700);
C.header=roles.headerEmployee;for(const[k,v]of Object.entries(roles.sidebars))C['sidebar'+k]=v;
screen('UC6.1_ChonThemKimTien','Thêm sản phẩm đã có trong đơn',4,[panel('Thêm vào dòng hiện có',[
text('SP001 – Kim tiền / M','heading'),text('Đã có: 2 cây • Thêm: 1 cây • Sau khi gộp: 3 cây','section','brand'),
row([select('Kích cỡ *','M',552),input('Số lượng thêm *','1',552)]),
actions([button('Hủy','UC6.1_GioHang','secondary'),button('Thêm vào đơn','UC6.1_GopDong')])
])],1540,29700);
function altOrder(key,total,q1,q2,paid,x,y){screen(key,'Chi tiết đơn hàng',4,[panel('Đơn hàng',[
row([text(q1===3?'DH003':'DH002','heading'),badge(paid?'Đã thanh toán':'Chờ thanh toán',paid?'success':'pending')]),
text('Khách hàng: KH001 – Nguyễn Minh Anh','body','muted'),
table(['Mã sản phẩm','Tên sản phẩm','Kích cỡ','Số lượng','Đơn giá bán','Thành tiền'],[['SP001','Kim tiền','M',q1,'150.000 ₫',q1===3?'450.000 ₫':'300.000 ₫'],...(q2?[['SP002','Trầu bà','M','1','90.000 ₫','90.000 ₫']]:[])]),
text('Tổng tiền: '+total,'heading','brand'),
notice(paid?'Đã thanh toán thành công. Tồn kho đã được giảm theo các dòng hàng.':'Đơn chờ thanh toán. Tồn kho chưa thay đổi.'),
actions([button('Về bán hàng','UC6.1_LapDon','secondary'),...(!paid?[button('Thanh toán',q1===3?'UC6.2_ThanhToan540':'UC6.2_ThanhToan300')]:[])])
])],x,y);}
altOrder('UC6.3_Don300','300.000 ₫',2,0,false,3080,29700);
altOrder('UC6.3_Don540','540.000 ₫',3,1,false,4620,29700);
function altPay(key,id,total,success,x,y){screen(key,'Xác nhận thanh toán',4,[panel('Thanh toán',[
text(id+' • KH001 – Nguyễn Minh Anh','section'),text('Tổng tiền: '+total,'heading','brand'),
row([select('Phương thức *','Tiền mặt',552),input('Số tiền nhận *',total,552)]),
text('☑  Tôi xác nhận đã nhận tiền từ khách hàng.','label'),
actions([button('Hủy',id==='DH002'?'UC6.3_Don300':'UC6.3_Don540','secondary'),button('Xác nhận thanh toán',success,'primary',240)])
])],x,y);}
altPay('UC6.2_ThanhToan300','DH002','300.000 ₫','UC6.2_DaThanhToan300',6160,29700);
altPay('UC6.2_ThanhToan540','DH003','540.000 ₫','UC6.2_DaThanhToan540',0,30800);
altOrder('UC6.2_DaThanhToan300','300.000 ₫',2,0,true,1540,30800);
altOrder('UC6.2_DaThanhToan540','540.000 ₫',3,1,true,3080,30800);
return await finish();
