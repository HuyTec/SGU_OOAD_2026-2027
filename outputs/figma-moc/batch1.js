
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

function login(key,err,x,y,filled=true){const l=box(key,[
box('Mộc / Thương hiệu',[
text('mộc.','heading','white',{fontSize:56}),text('Không gian xanh.\nQuản lý gọn gàng.','heading','white',{fontSize:38,width:400,textAutoResize:'HEIGHT'}),
text('Ứng dụng quản lý và bán hàng\ntại cửa hàng cây cảnh.','body','white',{fontSize:18}),
box('Thông điệp',[text('Mỗi ngày, một khởi đầu xanh.','label','white')],{paddingTop:200})
],{width:544,height:900,layoutSizingHorizontal:'FIXED',layoutSizingVertical:'FIXED',paddingLeft:64,paddingTop:100,itemSpacing:S[32],fills:[{type:'SOLID',color:V.dark}]}),
box('Đăng nhập',[
box('Form',[
text('Chào mừng trở lại','heading'),text('Đăng nhập để bắt đầu làm việc tại cửa hàng.','body','muted'),
input('Tên đăng nhập',filled?'huy.quanly':'Nhập tên đăng nhập',420,'UC1_DaNhap'),
input('Mật khẩu',filled?'••••••••••••':'Nhập mật khẩu',420,'UC1_DaNhap'),
...(err?[box('Lỗi đăng nhập',[text(err,'body','danger',{width:420,textAutoResize:'HEIGHT'})],{width:420})]:[]),
button('Đăng nhập',key==='UC1_ThieuDuLieu'?'UC1_ThieuDuLieu':filled?'UC2_DanhSach':'UC1_ThieuDuLieu','primary',420),
text('Phần mềm quản lý nội bộ cửa hàng','caption','muted')
],{width:420,itemSpacing:S[24]})
],{width:896,height:900,layoutSizingHorizontal:'FIXED',layoutSizingVertical:'FIXED',primaryAxisAlignItems:'CENTER',counterAxisAlignItems:'CENTER',fills:[{type:'SOLID',color:V.bg}]})
],{layoutMode:'HORIZONTAL',width:1440,height:900,layoutSizingHorizontal:'FIXED',layoutSizingVertical:'FIXED',itemSpacing:0,x,y});made[key]=l;}
login('UC1_DangNhap',null,0,0,false);login('UC1_DaNhap',null,1540,0);login('UC1_ThieuDuLieu','Vui lòng nhập tên đăng nhập và mật khẩu.',3080,0,false);
login('UC1_SaiThongTin','Tên đăng nhập hoặc mật khẩu không chính xác.',4620,0);
login('UC1_NgungHoatDong','Tài khoản đã ngừng hoạt động. Vui lòng liên hệ quản lý.',6160,0);
const products=[['SP001','Kim tiền','Cây nội thất','Chậu','150.000 ₫','Đang hiển thị'],['SP002','Trầu bà','Cây nội thất','Chậu','90.000 ₫','Đang hiển thị'],['SP003','Lưỡi hổ','Cây nội thất','Chậu','120.000 ₫','Đang hiển thị'],['SP004','Sen đá','Cây để bàn','Chậu','45.000 ₫','Đang hiển thị'],['SP005','Chậu đất nung','Phụ kiện','Cái','60.000 ₫','Đã ẩn']];
screen('UC2_DanhSach','Sản phẩm',0,[panel('Tìm và lọc',[row([input('Tìm kiếm','Mã hoặc tên sản phẩm',400,'UC2_KhongKetQua'),select('Loại sản phẩm'),select('Hiển thị','Đang hiển thị'),button('Thêm sản phẩm','UC2_Them')],{itemSpacing:S[12]})]),panel('Danh sách sản phẩm',[table(['Mã sản phẩm','Tên sản phẩm','Loại','Đơn vị','Giá bán','Hiển thị'],products,['UC2_ChiTiet','UC2_ChiTiet','UC2_ChiTiet','UC2_ChiTiet','UC2_ChiTietAn'])])],0,1100);
screen('UC2_KhongKetQua','Sản phẩm',0,[panel('Tìm và lọc',[row([input('Tìm kiếm','Không có sản phẩm',400),select('Loại sản phẩm'),select('Hiển thị'),button('Đặt lại','UC2_DanhSach','secondary')])]),panel('Danh sách',[empty('Không tìm thấy sản phẩm','Thử tìm bằng mã hoặc tên khác.')])],1540,1100);
form('UC2_Them','Thêm sản phẩm',0,[['Mã sản phẩm *','SP006'],['Tên sản phẩm *','Cây bàng Singapore'],['Loại sản phẩm *','Cây nội thất'],['Đơn vị tính *','Chậu'],['Giá bán *','250.000 ₫'],['Kích cỡ *','M'],['Mô tả','Cây lá xanh, phù hợp không gian trong nhà.'],['Hình ảnh','Chọn ảnh từ máy tính']],'UC2_ThanhCong','UC2_DanhSach',3080,1100);
form('UC2_LoiDuLieu','Thêm sản phẩm',0,[['Mã sản phẩm *','SP001'],['Tên sản phẩm *','Cây bàng Singapore'],['Loại sản phẩm *','Cây nội thất'],['Đơn vị tính *','Chậu'],['Giá bán *','-100'],['Kích cỡ *','M']],'UC2_ThanhCong','UC2_DanhSach',4620,1100,[notice('Mã sản phẩm đã tồn tại. Giá bán phải là số hợp lệ.',true)]);
form('UC2_Sua','Sửa sản phẩm',0,[['Mã sản phẩm','SP001'],['Tên sản phẩm *','Kim tiền'],['Loại sản phẩm *','Cây nội thất'],['Đơn vị tính *','Chậu'],['Giá bán *','150.000 ₫'],['Mô tả','Cây lá xanh, dễ chăm sóc.']],'UC2_ThanhCong','UC2_DanhSach',6160,1100);
function productDetail(key,hidden,x){screen(key,'Thông tin sản phẩm',0,[panel('Thông tin',[row([text('Kim tiền','heading'),badge(hidden?'Đã ẩn':'Đang hiển thị',hidden?'neutral':'success')]),text('SP001  •  Cây nội thất  •  Đơn vị: Chậu','body','muted'),text('Giá bán: 150.000 ₫','section'),text('Cây lá xanh, dễ chăm sóc.'),table(['Kích cỡ','Sản phẩm','Tồn kho','Ngưỡng','Đơn giá','Trạng thái'],[['M','Kim tiền','12','5','150.000 ₫','Còn hàng'],['L','Kim tiền','8','3','220.000 ₫','Còn hàng']]),actions([button('Quay lại','UC2_DanhSach','secondary'),button('Sửa','UC2_Sua','secondary'),button(hidden?'Khôi phục':'Ẩn sản phẩm',hidden?'UC2_XacNhanKhoiPhuc':'UC2_XacNhanAn',hidden?'primary':'danger')])])],x,2200);}
productDetail('UC2_ChiTiet',false,0);productDetail('UC2_ChiTietAn',true,1540);
confirm('UC2_XacNhanAn','Ẩn sản phẩm','Ẩn SP001 – Kim tiền khỏi danh sách đang hiển thị?',0,'UC2_ChiTietAn','UC2_ChiTiet',3080,2200,true);
confirm('UC2_XacNhanKhoiPhuc','Khôi phục sản phẩm','Hiển thị lại SP001 – Kim tiền?',0,'UC2_ChiTiet','UC2_ChiTietAn',4620,2200);
screen('UC2_ThanhCong','Sản phẩm',0,[notice('Đã lưu thông tin sản phẩm.'),panel('Danh sách',[table(['Mã sản phẩm','Tên sản phẩm','Loại','Đơn vị','Giá bán','Hiển thị'],products,['UC2_ChiTiet']),actions([button('Về danh sách','UC2_DanhSach','secondary')])])],6160,2200);
screen('UC3_DanhSach','Khách hàng',1,[panel('Tra cứu',[row([input('Tìm kiếm','Mã, họ tên hoặc số điện thoại',680,'UC3_KhongKetQua'),button('Thêm khách hàng','UC3_Them')],{width:1128,primaryAxisAlignItems:'SPACE_BETWEEN'})]),panel('Khách hàng',[table(['Mã khách hàng','Họ tên','Số điện thoại','Địa chỉ','Đơn đã thanh toán','Thao tác'],[['KH001','Nguyễn Minh Anh','0901234567','Quận 1, TP.HCM','1','Xem chi tiết'],['KH002','Trần Hoàng Nam','0912345678','Quận 3, TP.HCM','0','Xem chi tiết']],['UC3_ChiTiet','UC3_ChiTiet'])])],0,3300);
form('UC3_Them','Thêm khách hàng',1,[['Mã khách hàng','Tạo tự động'],['Họ tên *','Lê Thu Hà'],['Số điện thoại *','0934567890'],['Địa chỉ','Quận 5, TP.HCM']],'UC3_ThanhCong','UC3_DanhSach',1540,3300);
form('UC3_Sua','Cập nhật khách hàng',1,[['Mã khách hàng','KH001'],['Họ tên *','Nguyễn Minh Anh'],['Số điện thoại *','0901234567'],['Địa chỉ','Quận 1, TP.HCM']],'UC3_ThanhCong','UC3_ChiTiet',3080,3300);
screen('UC3_ChiTiet','Thông tin khách hàng',1,[panel('Hồ sơ',[text('Nguyễn Minh Anh','heading'),text('KH001  •  0901234567  •  Quận 1, TP.HCM','body','muted'),actions([button('Quay lại','UC3_DanhSach','secondary'),button('Cập nhật','UC3_Sua')])]),panel('Lịch sử mua hàng',[text('Lịch sử mua hàng','section'),table(['Mã đơn hàng','Khách hàng','Ngày lập','Tổng tiền','Trạng thái','Thao tác'],[['DH001','Nguyễn Minh Anh','03/12/2026','390.000 ₫','Đã thanh toán','Xem đơn']],['UC6_DaThanhToan'])])],4620,3300);
form('UC3_LoiDuLieu','Thêm khách hàng',1,[['Mã khách hàng','Tạo tự động'],['Họ tên *','Lê Thu Hà'],['Số điện thoại *','0901234567'],['Địa chỉ','Quận 5, TP.HCM']],'UC3_ThanhCong','UC3_DanhSach',6160,3300,[notice('Số điện thoại đã được sử dụng. Vui lòng kiểm tra lại.',true)]);
screen('UC3_KhongKetQua','Khách hàng',1,[panel('Tra cứu',[input('Tìm kiếm','Không có khách hàng',680),button('Đặt lại tìm kiếm','UC3_DanhSach','secondary',200)]),panel('Kết quả',[empty('Không tìm thấy khách hàng','Kiểm tra mã, họ tên hoặc số điện thoại.')])],0,4400);
screen('UC3_ThanhCong','Khách hàng',1,[notice('Đã lưu thông tin khách hàng.'),panel('Hoàn tất',[text('Thông tin đã được cập nhật.','section'),button('Về danh sách','UC3_DanhSach')])],1540,4400);
return await finish();
