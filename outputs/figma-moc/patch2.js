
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

const FR={"UC1_DangNhap":"3:53","UC1_DaNhap":"3:75","UC1_ThieuDuLieu":"3:97","UC1_SaiThongTin":"3:121","UC1_NgungHoatDong":"3:145","UC2_DanhSach":"3:169","UC2_KhongKetQua":"3:304","UC2_Them":"3:360","UC2_LoiDuLieu":"3:436","UC2_Sua":"3:505","UC2_ChiTiet":"3:572","UC2_ChiTietAn":"3:664","UC2_XacNhanAn":"3:756","UC2_XacNhanKhoiPhuc":"3:799","UC2_ThanhCong":"3:842","UC3_DanhSach":"3:964","UC3_Them":"3:1050","UC3_Sua":"3:1108","UC3_ChiTiet":"3:1166","UC3_LoiDuLieu":"3:1240","UC3_KhongKetQua":"3:1300","UC3_ThanhCong":"3:1345","UC4.4_TraCuu":"4:953","UC4.4_TatCa":"4:1057","UC4.4_VoHieuHoa":"4:1174","UC4.4_KhongKetQua":"4:1252","UC4.4_DanhSachTrong":"4:1303","UC4.1_ThemNhanVien":"4:1354","UC4.1_LoiNhapLieu":"4:1430","UC4.1_TrungTenDangNhap":"4:1508","UC4.1_ThanhCong":"4:1586","UC4.4_SauThem":"4:1629","UC4.4_ChiTiet":"4:1744","UC4.4_ChiTietVoHieuHoa":"4:1817","UC4.2_XacNhanDoiTrangThai":"4:1890","UC4.2_XacNhanKichHoat":"4:1935","UC4.2_TrungTrangThai":"4:1980","UC4.2_DaVoHieuHoa":"4:2022","UC4.2_DaKichHoat":"4:2091","UC4.3_SuaThongTin":"4:2160","UC4.3_LoiDuLieu":"4:2232","UC4.3_KhongThayDoi":"4:2306","UC4.3_KhongTimThay":"4:2346","UC4.3_ThanhCong":"4:2385","UC5.4_DanhSach":"5:1987","UC5.4_KhongKetQua":"5:2091","UC5.1_LapPhieu":"5:2142","UC5.1_DaThemDong":"5:2210","UC5.1_LoiDuLieu":"5:2318","UC5.4_ChiTiet":"5:2388","UC5.2_DaXacNhan":"5:2483","UC5.3_DaHuy":"5:2575","UC5.2_XacNhanNhapHang":"5:2666","UC5.3_XacNhanHuy":"5:2710","UC6.3_DanhSach_QuanLy":"6:2518","UC6.3_ChiTiet_QuanLy":"6:2622","UC6.4_XacNhanHuy_QuanLy":"6:2713","UC6.4_DaHuy_QuanLy":"6:2756","UC6.3_DanhSach":"6:2859","UC6.1_LapDon":"6:2957","UC6.1_MotDong":"6:3032","UC6.1_GioHang":"6:3115","UC6.1_GopDong":"6:3209","UC6.1_ChonKichCo":"6:3303","UC6.1_ChonTrauBa":"6:3347","UC6.1_ChonKhachHang":"6:3391","UC6.1_ThieuKhachHang":"6:3454","UC6.1_ThieuTon":"6:3485","UC6.3_ChiTiet":"6:3516","UC6_DaThanhToan":"6:3604","UC6.4_DaHuy":"6:3689","UC6.2_XacNhanThanhToan":"6:3773","UC6.2_ChuyenKhoan":"6:3826","UC6.2_ThieuTien":"6:3879","UC6.2_ChuaXacNhanNhanTien":"6:3934","UC6.2_ThieuTon":"6:3989","UC6.2_DaThanhToanChuyenKhoan":"6:4022","UC6.4_XacNhanHuy":"6:4059","UC6.3_KhongKetQua":"6:4094","UC7.1_TraCuu":"7:3481","UC7.1_CanhBao":"7:3624","UC7.1_HetHang":"7:3715","UC7.1_KhongKetQua":"7:3793","UC7.2_DieuChinh":"7:3844","UC7.2_XacNhan":"7:3907","UC7.2_ThanhCong":"7:3950","UC7.2_SauDieuChinh":"7:4019","UC7.2_LoiDuLieu":"7:4108","UC7.2_KhongThayDoi":"7:4173","UC8.1_DoanhThu":"7:4238","UC8.2_SanPham":"7:4332","UC8.2_TangDan":"7:4435","UC8.3_TonKho":"7:4538","UC8.4_KhachHang":"7:4653","UC8_LoiKhoangNgay":"7:4740","UC8_KhongCoDuLieu":"7:4797","UC2_SauAn":"8:4451","UC2_SauThem":"8:4581","UC2_ChiTietMoi":"8:4724","UC3_SauThem":"8:4796","UC4.4_SauVoHieuHoa":"8:4894","UC4.4_SauKichHoat":"8:4972","UC4.3_SuaNV004":"8:5050","UC4.3_KhongThayDoiNV004":"8:5122","UC5.4_SauXacNhan":"8:5162","UC5.4_SauHuy":"8:5229","UC2_DanhSach_NhanVien":"8:5296","UC2_ChiTiet_NhanVien":"8:5416","UC3_DanhSach_NhanVien":"8:5490","UC3_Them_NhanVien":"8:5555","UC3_SauThem_NhanVien":"8:5605","UC3_ChiTiet_NhanVien":"8:5677","UC5.4_DanhSach_NhanVien":"8:5740","UC5.4_ChiTiet_NhanVien":"8:5808","UC6.3_SauThanhToan":"8:5886","UC6.3_SauHuy":"8:5945","UC6.1_Desktop1366x768":"9:5818","UC1_DangNhapNhanVien":"9:5867","UC6.3_DaThanhToan_QuanLy":"9:5882","UC6.3_SauThanhToan_QuanLy":"10:5697","UC6.1_ChonThemKimTien":"10:5764","UC6.3_Don300":"10:5808","UC6.3_Don540":"10:5878","UC6.2_ThanhToan300":"10:5961","UC6.2_ThanhToan540":"10:6006","UC6.2_DaThanhToan300":"10:6051","UC6.2_DaThanhToan540":"10:6119"},fixLinks=[],removed=[];
function q(k,sel='INSTANCE'){return $fig.query(sel,$fig.get(FR[k]));}
function redirect(k,label,to){q(k).filter(n=>n.name==='Action:'+label).each(n=>fixLinks.push({from:n.id,to}));}
redirect('UC6.1_MotDong','Lưu đơn','UC6.3_Don300');redirect('UC6.1_GopDong','Lưu đơn','UC6.3_Don540');
for(const key of ['UC6.1_GioHang','UC6.1_GopDong'])q(key).filter(n=>n.name==='SP001').each(n=>{const child=n.children.find(c=>c.type==='TEXT'&&c.name==='SP001');if(child&&child.type==='TEXT'&&child.characters==='SP001')fixLinks.push({from:n.id,to:'UC6.1_ChonThemKimTien'});});
for(const key of ['UC6.1_LapDon','UC6.1_MotDong','UC6.1_GioHang','UC6.1_GopDong'])q(key).filter(n=>n.name==='SP001').each(n=>{const child=n.children.find(c=>c.type==='TEXT'&&c.name==='SP001');if(child&&child.type==='TEXT'&&child.characters==='SP003')removed.push(n.id);});
q('UC1_DangNhapNhanVien').filter(n=>n.name==='Tên đăng nhập'||n.name==='Mật khẩu').each(n=>fixLinks.push({from:n.id,to:'UC1_DangNhapNhanVien'}));
q('UC2_ChiTiet_NhanVien').filter(n=>n.name==='Dòng 1').set({props:{C3:'15'}});
q('UC3_ChiTiet').filter(n=>n.name==='Dòng 1').each(n=>fixLinks.push({from:n.id,to:'UC6.3_DaThanhToan_QuanLy'}));
q('UC2_Sua').filter(n=>n.name==='Action:Lưu').each(n=>fixLinks.push({from:n.id,to:'UC2_DanhSach'}));
q('UC6.3_DanhSach_QuanLy').filter(n=>n.name==='Action:Tra cứu').each(n=>fixLinks.push({from:n.id,to:'UC6.3_DanhSach_QuanLy'}));
q('UC6.4_DaHuy_QuanLy').filter(n=>n.name==='Action:Về danh sách').each(n=>fixLinks.push({from:n.id,to:'UC6.4_DaHuy_QuanLy'}));
const defs=[['Mã sản phẩm',95],['Tên sản phẩm',210],['Loại sản phẩm',145],['Đơn vị',80],['Kích cỡ',80],['Số lượng tồn',110],['Ngưỡng',95],['Tình trạng',185]];
function invComp(name,header){return $fig.component({name,x:-3400,y:header?90:0,width:1128,height:header?48:60,layoutMode:'HORIZONTAL',layoutSizingHorizontal:'FIXED',layoutSizingVertical:'FIXED',itemSpacing:0,fills:[{type:'SOLID',color:V[header?'bg':'white']}]},
defs.map(([label,w],i)=>box('Cột '+i,[text(label,header?'label':'body',header?'muted':'ink').textProp('C'+i)],{width:w,height:header?48:60,layoutSizingHorizontal:'FIXED',layoutSizingVertical:'FIXED',primaryAxisAlignItems:'CENTER',paddingLeft:S[8]})));}
const irow=invComp('Table/InventoryRow',false),ihead=invComp('Table/InventoryHeader',true);
const inventory=[['SP001','Kim tiền','Cây nội thất','Chậu','M','17','5','Còn hàng'],['SP001','Kim tiền','Cây nội thất','Chậu','L','8','5','Còn hàng'],['SP002','Trầu bà','Cây nội thất','Chậu','M','30','5','Còn hàng'],['SP003','Lưỡi hổ','Cây nội thất','Chậu','M','5','5','Sắp hết'],['SP004','Sen đá','Cây để bàn','Chậu','S','0','5','Hết hàng'],['SP005','Chậu đất nung • Ẩn','Phụ kiện','Cái','M','3','5','Sắp hết']];
const stocksets={'UC7.1_TraCuu':inventory,'UC7.1_CanhBao':[inventory[3],inventory[5]],'UC7.1_HetHang':[inventory[4]],'UC7.2_ThanhCong':[[...inventory[0].slice(0,5),'16','5','Còn hàng']],'UC7.2_SauDieuChinh':[[...inventory[0].slice(0,5),'16','5','Còn hàng'],inventory[1]]};
for(const[key,data]of Object.entries(stocksets)){
const tab=box('Bảng dữ liệu',[ $fig.instance(ihead),...data.map((a,j)=>link($fig.instance(irow,{name:'Tồn '+j,props:Object.fromEntries(a.map((s,i)=>['C'+i,s]))}),key==='UC7.1_TraCuu'&&j===0?'UC7.2_DieuChinh':null)) ],{width:1128,layoutSizingHorizontal:'FIXED',itemSpacing:0});
q(key,'FRAME').filter(n=>n.name==='Bảng dữ liệu').each(n=>$fig.get(n.id).replace(tab));
}
$fig.query('FRAME').filter(n=>n.name==='Row'&&n.primaryAxisAlignItems==='SPACE_BETWEEN'&&n.layoutSizingHorizontal==='HUG'&&n.parent&&n.parent.type==='FRAME'&&n.parent.name!=='Bảng dữ liệu').each(n=>{
const p=n.parent;const w=p.width-p.paddingLeft-p.paddingRight;if(w>n.width)$fig.get(n.id).set({width:w,layoutSizingHorizontal:'FIXED'});
});
const docStyles=[['brand',56],['hero',38],['intro',18]];const DS={};for(const[k,size]of docStyles)DS[k]=$fig.textStyle({name:'Mộc/Brand/'+k,fontName:{family:'Inter',style:k==='intro'?'Regular':'Semi Bold'},fontSize:size,lineHeight:{unit:'PERCENT',value:140}});
for(const key of ['UC1_DangNhap','UC1_DaNhap','UC1_ThieuDuLieu','UC1_SaiThongTin','UC1_NgungHoatDong','UC1_DangNhapNhanVien']){
q(key,'TEXT').filter(n=>n.characters==='mộc.').set({textStyle:DS.brand});
q(key,'TEXT').filter(n=>n.characters.startsWith('Không gian xanh.')).set({textStyle:DS.hero});
q(key,'TEXT').filter(n=>n.characters.startsWith('Ứng dụng quản lý')).set({textStyle:DS.intro});
}
await $fig.done();
return {fixLinks,removed,links:links.map(({p,to})=>({from:p.node.id,to})),inventoryComponents:{row:irow.node.id,head:ihead.node.id},updated:Object.values(FR)};

