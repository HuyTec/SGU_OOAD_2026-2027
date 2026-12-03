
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

function orderList(key,manager,x,y){screen(key,'Đơn hàng',4,[
panel('Tra cứu đơn hàng',[
row([input('Mã đơn hàng','Tất cả mã đơn',320),input('Khách hàng','Tất cả khách hàng',384),select('Trạng thái','Tất cả',400)],{itemSpacing:S[12]}),
row([input('Từ ngày lập','01/12/2026',320),input('Đến ngày lập','03/12/2026',320),button('Tra cứu','UC6.3_KhongKetQua','secondary'),...(!manager?[button('Lập đơn hàng','UC6.1_LapDon')]:[])],{itemSpacing:S[12]})
]),panel('Danh sách đơn hàng',[table(['Mã đơn','Khách hàng','Ngày lập','Tổng tiền','Trạng thái','Thao tác'],[['DH001','Nguyễn Minh Anh','03/12/2026','390.000 ₫','Chờ thanh toán','Xem chi tiết'],['DH000','Trần Hoàng Nam','02/12/2026','120.000 ₫','Đã hủy','Xem chi tiết']],[manager?'UC6.3_ChiTiet_QuanLy':'UC6.3_ChiTiet',manager?'UC6.4_DaHuy_QuanLy':'UC6.4_DaHuy'])])
],x,y);}
orderList('UC6.3_DanhSach_QuanLy',true,0,13200);
screen('UC6.3_ChiTiet_QuanLy','Chi tiết đơn hàng',4,[panel('Đơn hàng',[row([text('DH001','heading'),badge('Chờ thanh toán')]),text('Khách hàng: Nguyễn Minh Anh • KH001 • 0901234567'),table(['Mã sản phẩm','Tên sản phẩm','Kích cỡ','Số lượng','Đơn giá bán','Thành tiền'],[['SP001','Kim tiền','M','2','150.000 ₫','300.000 ₫'],['SP002','Trầu bà','M','1','90.000 ₫','90.000 ₫']]),text('Tổng tiền: 390.000 ₫','heading','brand'),notice('Đơn đang chờ thanh toán. Tồn kho chưa bị trừ hoặc giữ chỗ.'),actions([button('Quay lại','UC6.3_DanhSach_QuanLy','secondary'),button('Hủy đơn','UC6.4_XacNhanHuy_QuanLy','danger')])])],1540,13200);
confirm('UC6.4_XacNhanHuy_QuanLy','Hủy đơn hàng','Hủy DH001 đang chờ thanh toán? Thao tác không làm thay đổi tồn kho.',4,'UC6.4_DaHuy_QuanLy','UC6.3_ChiTiet_QuanLy',3080,13200,true);
screen('UC6.4_DaHuy_QuanLy','Chi tiết đơn hàng',4,[notice('Đã hủy DH001. Tồn kho không thay đổi.'),panel('Đơn hàng',[text('DH001 • Nguyễn Minh Anh','heading'),badge('Đã hủy','cancelled'),text('Tổng tiền: 390.000 ₫','section'),button('Về danh sách','UC6.3_DanhSach_QuanLy','secondary')])],4620,13200);
const employeeHeader=$fig.component({name:'Header/Employee',x:-2600,y:0,width:1224,height:84,layoutMode:'HORIZONTAL',layoutSizingHorizontal:'FIXED',layoutSizingVertical:'FIXED',counterAxisAlignItems:'CENTER',primaryAxisAlignItems:'SPACE_BETWEEN',paddingLeft:S[24],paddingRight:S[24],fills:[{type:'SOLID',color:V.white}]},[
box('Heading',[text('Bán hàng','heading').textProp('Title'),text('Cửa hàng cây cảnh Mộc','caption','muted').textProp('Subtitle')],{itemSpacing:2}),
box('User',[text('Trần Thảo Vy','label'),text('Nhân viên','caption','muted')],{itemSpacing:2,counterAxisAlignItems:'MAX'})
]);
const esides={}; for(const active of [0,1,3,4])esides[active]=$fig.component({name:'Sidebar/Employee/'+active,x:-2600,y:120+active*1000,width:216,height:868,layoutMode:'VERTICAL',layoutSizingHorizontal:'FIXED',layoutSizingVertical:'FIXED',counterAxisAlignItems:'CENTER',paddingTop:S[24],itemSpacing:S[8],fills:[{type:'SOLID',color:V.white}]},[
box('Logo',[text('mộc.','heading','brand'),text('CỬA HÀNG CÂY CẢNH','caption','muted')],{width:184,paddingBottom:S[24],itemSpacing:S[8]}),
...[0,1,3,4].map(j=>$fig.instance(j===active?C.navActive:C.nav,{name:'Nav:'+j,props:{Label:names[j]}}))
]);
const card=$fig.component({name:'Product/POS',x:-2600,y:5300,width:300,height:144,layoutMode:'VERTICAL',layoutSizingHorizontal:'FIXED',layoutSizingVertical:'FIXED',paddingLeft:S[16],paddingRight:S[16],paddingTop:S[16],paddingBottom:S[16],itemSpacing:S[8],cornerRadius:R,fills:[{type:'SOLID',color:V.white}],strokes:[{type:'SOLID',color:V.border}],strokeWeight:1},[
text('SP001','caption','muted').textProp('Code'),text('Kim tiền','section').textProp('Name'),text('150.000 ₫','section','brand').textProp('Price'),text('M: 17 • L: 8','caption','muted').textProp('Stock')
]);
await $fig.done();C.header=employeeHeader.node.id; for(const [k,v] of Object.entries(esides))C['sidebar'+k]=v.node.id;
const roleComponents={headerEmployee:C.header,sidebars:Object.fromEntries(Object.entries(esides).map(([k,v])=>[k,v.node.id])),productCard:card.node.id};
orderList('UC6.3_DanhSach',false,6160,13200);
function cartLine(name,code,qty,price,total){return box('Dòng hàng '+code,[
row([text(name,'section'),text(total,'label')],{width:444,layoutSizingHorizontal:'FIXED',primaryAxisAlignItems:'SPACE_BETWEEN'}),
text(code+' • Kích cỡ M • '+price,'caption','muted'),
row([button('−','UC6.1_GioHang','secondary',44),text(qty,'label'),button('+','UC6.1_GopDong','secondary',44)],{itemSpacing:S[12]})
],{width:444,layoutSizingHorizontal:'FIXED',itemSpacing:S[8],paddingBottom:S[16]});}
function pos(key,n,x,y,w=1440,h=900){screen(key,'Bán hàng tại quầy',4,[
row([
panel('Chọn sản phẩm',[
input('Tìm sản phẩm','Mã hoặc tên sản phẩm',612),
row([link($fig.instance(card,{props:{Code:'SP001',Name:'Kim tiền',Price:'150.000 ₫',Stock:'M: 17 • L: 8'}}),'UC6.1_ChonKichCo'),link($fig.instance(card,{props:{Code:'SP002',Name:'Trầu bà',Price:'90.000 ₫',Stock:'M: 30'}}),'UC6.1_ChonTrauBa')],{itemSpacing:S[12]}),
row([link($fig.instance(card,{props:{Code:'SP003',Name:'Lưỡi hổ',Price:'120.000 ₫',Stock:'M: 5'}}),'UC6.1_ChonKichCo'),link($fig.instance(card,{props:{Code:'SP004',Name:'Sen đá',Price:'45.000 ₫',Stock:'S: 0 • Hết hàng'}}),'UC6.1_ThieuTon')],{itemSpacing:S[12]}),
text('Chọn sản phẩm để xem kích cỡ và thêm vào đơn.','caption','muted')
],{width:660}),
panel('Đơn hàng tại quầy',[
row([text('Đơn hàng mới','section'),text(n+' dòng hàng','caption','muted')],{width:444,layoutSizingHorizontal:'FIXED',primaryAxisAlignItems:'SPACE_BETWEEN'}),
input('Khách hàng *',n?'KH001 – Nguyễn Minh Anh':'Tìm mã, tên hoặc số điện thoại',444,'UC6.1_ChonKhachHang'),
...(n?[cartLine('Kim tiền','SP001',key==='UC6.1_GopDong'?'3':'2','150.000 ₫',key==='UC6.1_GopDong'?'450.000 ₫':'300.000 ₫'),...(n>=2?[cartLine('Trầu bà','SP002','1','90.000 ₫','90.000 ₫')]:[])]:[box('Đơn trống',[text('Đơn hàng chưa có sản phẩm','label','muted'),text('Chọn sản phẩm ở bên trái.','caption','muted')],{height:230,primaryAxisAlignItems:'CENTER'})]),
row([text('Tổng tiền','section'),text(n===0?'0 ₫':n===1?'300.000 ₫':key==='UC6.1_GopDong'?'540.000 ₫':'390.000 ₫','heading','brand')],{width:444,layoutSizingHorizontal:'FIXED',primaryAxisAlignItems:'SPACE_BETWEEN'}),
text('Lưu đơn chưa trừ hoặc giữ chỗ tồn kho.','caption','muted'),
row([button('Hủy','UC6.3_DanhSach','secondary',152),button('Lưu đơn',n?'UC6.3_ChiTiet':'UC6.1_ThieuKhachHang','primary',280)],{itemSpacing:S[12]})
],{width:492})
],{itemSpacing:S[24],counterAxisAlignItems:'MIN'})
],x,y,'Chọn hàng, chọn khách và lập đơn tại quầy',w,h);}
pos('UC6.1_LapDon',0,0,14300);pos('UC6.1_MotDong',1,1540,14300);pos('UC6.1_GioHang',2,3080,14300);pos('UC6.1_GopDong',2,4620,14300);
screen('UC6.1_ChonKichCo','Chọn kích cỡ và số lượng',4,[panel('Thêm sản phẩm vào đơn',[
text('SP001 – Kim tiền','heading'),text('Giá bán: 150.000 ₫','section','brand'),
row([select('Kích cỡ *','M • Tồn 17',552),input('Số lượng *','2',552)]),
actions([button('Hủy','UC6.1_LapDon','secondary'),button('Thêm vào đơn','UC6.1_MotDong')])
])],6160,14300);
screen('UC6.1_ChonTrauBa','Chọn kích cỡ và số lượng',4,[panel('Thêm sản phẩm vào đơn',[
text('SP002 – Trầu bà','heading'),text('Giá bán: 90.000 ₫','section','brand'),row([select('Kích cỡ *','M • Tồn 30',552),input('Số lượng *','1',552)]),
actions([button('Hủy','UC6.1_MotDong','secondary'),button('Thêm vào đơn','UC6.1_GioHang')])
])],0,15400);
screen('UC6.1_ChonKhachHang','Chọn khách hàng',4,[panel('Tìm khách hàng',[input('Tìm kiếm','Nguyễn Minh Anh',680),table(['Mã khách hàng','Họ tên','Số điện thoại','Địa chỉ','Lựa chọn',''],[['KH001','Nguyễn Minh Anh','0901234567','Quận 1','Chọn khách','']],['UC6.1_GioHang']),button('Quay lại','UC6.1_GioHang','secondary')])],1540,15400);
screen('UC6.1_ThieuKhachHang','Lập đơn hàng',4,[notice('Vui lòng chọn khách hàng và thêm ít nhất một dòng hàng.',true),panel('Hoàn thiện đơn',[button('Quay lại đơn hàng','UC6.1_LapDon','secondary',224)])],3080,15400);
screen('UC6.1_ThieuTon','Chọn sản phẩm',4,[notice('Sen đá / S đã hết hàng. Không thể thêm số lượng yêu cầu.',true),panel('Điều chỉnh lựa chọn',[button('Quay lại đơn hàng','UC6.1_LapDon','secondary',224)])],4620,15400);
function orderDetail(key,paid=false,cancelled=false,x=0,y=16500){screen(key,'Chi tiết đơn hàng',4,[panel('Đơn hàng',[
row([text('DH001','heading'),badge(paid?'Đã thanh toán':cancelled?'Đã hủy':'Chờ thanh toán',paid?'success':cancelled?'cancelled':'pending')],{width:1128,layoutSizingHorizontal:'FIXED',primaryAxisAlignItems:'SPACE_BETWEEN'}),
text('Khách hàng: Nguyễn Minh Anh • KH001 • 0901234567'),
text('Người lập: Trần Thảo Vy • 03/12/2026 10:00','body','muted'),
table(['Mã sản phẩm','Tên sản phẩm','Kích cỡ','Số lượng','Đơn giá bán','Thành tiền'],[['SP001','Kim tiền','M','2','150.000 ₫','300.000 ₫'],['SP002','Trầu bà','M','1','90.000 ₫','90.000 ₫']]),
row([text('Tổng tiền','section'),text('390.000 ₫','heading','brand')],{width:1128,layoutSizingHorizontal:'FIXED',primaryAxisAlignItems:'SPACE_BETWEEN'}),
...(paid?[text('Tiền mặt • Nhận 400.000 ₫ • Tiền thừa 10.000 ₫\nThanh toán lúc 03/12/2026 10:05 • Trần Thảo Vy','body','muted'),notice('Thanh toán thành công. Tồn Kim tiền/M: 15; Trầu bà/M: 29.')]:[notice(cancelled?'Đã hủy đơn. Tồn kho không thay đổi.':'Đang chờ thanh toán. Chưa trừ hoặc giữ chỗ tồn kho.')]),
actions([button('Quay lại','UC6.3_DanhSach','secondary'),...(!paid&&!cancelled?[button('Hủy đơn','UC6.4_XacNhanHuy','danger'),button('Thanh toán','UC6.2_XacNhanThanhToan')]:[])])
])],x,y);}
orderDetail('UC6.3_ChiTiet',false,false,0);orderDetail('UC6_DaThanhToan',true,false,1540);orderDetail('UC6.4_DaHuy',false,true,3080);
function pay(key,method,amount,error,x,y,checked=true){screen(key,'Xác nhận thanh toán',4,[panel('Thanh toán tại quầy',[
row([text('DH001','heading'),badge('Chờ thanh toán')],{width:1128,layoutSizingHorizontal:'FIXED',primaryAxisAlignItems:'SPACE_BETWEEN'}),
text('KH001 – Nguyễn Minh Anh • 2 dòng hàng','body','muted'),text('Tổng tiền: 390.000 ₫','heading','brand'),
row([select('Phương thức *',method,552,method==='Tiền mặt'?'UC6.2_ChuyenKhoan':'UC6.2_XacNhanThanhToan'),input('Số tiền nhận *',amount,552)]),
link(row([text(checked?'☑':'☐','section','brand'),text('Tôi xác nhận đã nhận tiền từ khách hàng.','label')]),checked?'UC6.2_ChuaXacNhanNhanTien':'UC6.2_XacNhanThanhToan'),
...(error?[notice(error,true)]:[]),
notice('Tồn kho của tất cả dòng hàng được kiểm tra trước khi hoàn tất thanh toán.'),
actions([button('Hủy','UC6.3_ChiTiet','secondary'),button('Xác nhận thanh toán',error?key:method==='Chuyển khoản'?'UC6.2_DaThanhToanChuyenKhoan':'UC6_DaThanhToan','primary',240)])
])],x,y);}
pay('UC6.2_XacNhanThanhToan','Tiền mặt','400.000 ₫',null,4620,16500);
pay('UC6.2_ChuyenKhoan','Chuyển khoản','390.000 ₫',null,6160,16500);
pay('UC6.2_ThieuTien','Tiền mặt','300.000 ₫','Số tiền nhận chưa đủ tổng đơn. Đơn vẫn chờ thanh toán.',0,17600);
pay('UC6.2_ChuaXacNhanNhanTien','Tiền mặt','400.000 ₫','Vui lòng xác nhận đã nhận tiền trước khi tiếp tục.',1540,17600,false);
screen('UC6.2_ThieuTon','Thanh toán chưa hoàn tất',4,[notice('Trầu bà / M: cần 1, hiện còn 0. Toàn bộ tồn kho chưa thay đổi.',true),panel('DH001 đang chờ thanh toán',[text('Không có dòng hàng nào bị trừ tồn.','section'),text('Tổng đơn: 390.000 ₫','body','muted'),button('Về chi tiết đơn','UC6.3_ChiTiet','secondary',200)])],3080,17600);
screen('UC6.2_DaThanhToanChuyenKhoan','Chi tiết đơn hàng',4,[notice('Đã ghi nhận thanh toán chuyển khoản cho DH001.'),panel('Kết quả',[text('DH001 • Nguyễn Minh Anh','heading'),badge('Đã thanh toán','success'),text('Chuyển khoản • Số tiền nhận 390.000 ₫\nTổng tiền 390.000 ₫ • Tiền thừa 0 ₫','section'),notice('Tồn Kim tiền/M: 15; Trầu bà/M: 29.'),button('Về danh sách','UC6.3_DanhSach','secondary')])],4620,17600);
confirm('UC6.4_XacNhanHuy','Hủy đơn hàng','Hủy DH001 đang chờ thanh toán? Đơn chưa trừ tồn kho nên không hoàn tồn.',4,'UC6.4_DaHuy','UC6.3_ChiTiet',6160,17600,true);
screen('UC6.3_KhongKetQua','Đơn hàng',4,[panel('Tra cứu đơn',[row([input('Mã đơn hàng','DH999',400),input('Khách hàng','',400),button('Đặt lại','UC6.3_DanhSach','secondary')])]),panel('Kết quả',[empty('Không tìm thấy đơn hàng','Thay đổi mã đơn, khách hàng, khoảng ngày lập hoặc trạng thái.')])],0,18700);
return {...await finish(),roleComponents};
