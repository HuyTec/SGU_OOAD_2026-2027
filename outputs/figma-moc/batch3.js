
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

const imports=[['PN001','03/12/2026 09:00','Nguyễn Nhật Huy','1.100.000 ₫','Chờ xác nhận','Xem chi tiết'],['PN000','02/12/2026 10:00','Nguyễn Nhật Huy','500.000 ₫','Đã xác nhận','Xem chi tiết'],['PN099','01/12/2026 14:00','Nguyễn Nhật Huy','300.000 ₫','Đã hủy','Xem chi tiết']];
screen('UC5.4_DanhSach','Nhập hàng',3,[panel('Tra cứu phiếu nhập',[row([input('Mã phiếu nhập','Nhập mã phiếu',480,'UC5.4_KhongKetQua'),select('Trạng thái phiếu','Tất cả',280),button('Lập phiếu nhập','UC5.1_LapPhieu')],{width:1128,primaryAxisAlignItems:'SPACE_BETWEEN'})]),panel('Danh sách phiếu nhập',[table(['Mã phiếu','Thời điểm lập','Người lập','Tổng giá trị','Trạng thái','Thao tác'],imports,['UC5.4_ChiTiet','UC5.2_DaXacNhan','UC5.3_DaHuy'])])],0,11000);
screen('UC5.4_KhongKetQua','Nhập hàng',3,[panel('Tra cứu phiếu nhập',[row([input('Mã phiếu nhập','PN999',680),select('Trạng thái phiếu','Tất cả')])]),panel('Danh sách',[empty('Không tìm thấy phiếu nhập','Thử mã phiếu hoặc trạng thái khác.'),button('Đặt lại','UC5.4_DanhSach','secondary')])],1540,11000);
function receiptForm(key,hasRows,error,x,y){screen(key,'Lập phiếu nhập',3,[panel('Chọn hàng nhập',[
row([select('Sản phẩm *','SP001 – Kim tiền',340),select('Kích cỡ *','M',180),input('Số lượng *',error?'0':'5',180),input('Đơn giá nhập *','100.000 ₫',200),button('Thêm dòng',error?'UC5.1_LoiDuLieu':'UC5.1_DaThemDong','secondary',164)],{itemSpacing:S[12]})
]),panel('Các dòng hàng',[
...(error?[notice('Số lượng phải là số nguyên dương; đơn giá nhập phải lớn hơn 0.',true)]:[]),
hasRows?table(['Mã sản phẩm','Tên sản phẩm','Kích cỡ','Số lượng','Đơn giá nhập','Thành tiền'],[['SP001','Kim tiền','M','5','100.000 ₫','500.000 ₫'],['SP002','Trầu bà','M','10','60.000 ₫','600.000 ₫']]):empty('Chưa có dòng hàng','Chọn sản phẩm, kích cỡ và thêm hàng vào phiếu.'),
row([text('Tổng giá trị','section'),text(hasRows?'1.100.000 ₫':'0 ₫','heading','brand')],{width:1128,primaryAxisAlignItems:'SPACE_BETWEEN'}),
actions([button('Hủy','UC5.4_DanhSach','secondary'),button('Lưu phiếu',hasRows&&!error?'UC5.4_ChiTiet':'UC5.1_LoiDuLieu')])
])],x,y);}
receiptForm('UC5.1_LapPhieu',false,false,3080,11000);receiptForm('UC5.1_DaThemDong',true,false,4620,11000);receiptForm('UC5.1_LoiDuLieu',false,true,6160,11000);
function receiptDetail(key,status,x,y){const pending=status==='Chờ xác nhận',confirmed=status==='Đã xác nhận';screen(key,'Chi tiết phiếu nhập',3,[panel('Chứng từ nhập hàng',[
row([text('PN001','heading'),badge(status,pending?'pending':confirmed?'success':'cancelled')],{width:1128,primaryAxisAlignItems:'SPACE_BETWEEN'}),
text('Người lập: Nguyễn Nhật Huy  •  Lập lúc: 03/12/2026 09:00','body','muted'),
...(confirmed?[text('Người xác nhận: Nguyễn Nhật Huy  •  03/12/2026 09:15','body','muted')]:[]),
table(['Mã sản phẩm','Tên sản phẩm','Kích cỡ','Số lượng','Đơn giá nhập','Thành tiền'],[['SP001','Kim tiền','M','5','100.000 ₫','500.000 ₫'],['SP002','Trầu bà','M','10','60.000 ₫','600.000 ₫']]),
row([text('Tổng giá trị','section'),text('1.100.000 ₫','heading','brand')],{width:1128,primaryAxisAlignItems:'SPACE_BETWEEN'}),
notice(pending?'Phiếu đang chờ xác nhận. Tồn kho chưa thay đổi.':confirmed?'Đã nhập hàng thành công. Tồn Kim tiền/M: 17; Trầu bà/M: 30.':'Phiếu đã hủy. Tồn kho không thay đổi.'),
actions([button('Quay lại','UC5.4_DanhSach','secondary'),...(pending?[button('Hủy phiếu','UC5.3_XacNhanHuy','danger'),button('Xác nhận nhập','UC5.2_XacNhanNhapHang', 'primary',180)]:[])])
])],x,y);}
receiptDetail('UC5.4_ChiTiet','Chờ xác nhận',0,12100);receiptDetail('UC5.2_DaXacNhan','Đã xác nhận',1540,12100);receiptDetail('UC5.3_DaHuy','Đã hủy',3080,12100);
confirm('UC5.2_XacNhanNhapHang','Xác nhận nhập hàng','PN001 • 2 dòng hàng • Tổng 1.100.000 ₫. Hãy đối chiếu hàng thực tế trước khi xác nhận.',3,'UC5.2_DaXacNhan','UC5.4_ChiTiet',4620,12100,false,[text('Kim tiền/M: 12 → 17\nTrầu bà/M: 20 → 30','body','brand')]);
confirm('UC5.3_XacNhanHuy','Hủy phiếu nhập','Hủy phiếu PN001 đang chờ xác nhận? Tồn kho không thay đổi.',3,'UC5.3_DaHuy','UC5.4_ChiTiet',6160,12100,true);
return await finish();
