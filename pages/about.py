import streamlit as st

st.title("🌊 Về Thủy Triều & Mặt Trăng")

st.markdown("""
Trang web này trực quan hóa dữ liệu thủy triều từ **NOAA (National Oceanic and Atmospheric Administration)**
kết hợp với dữ liệu pha Mặt Trăng, giúp bạn hiểu rõ hơn về mối tương quan giữa lực hấp dẫn của Mặt Trăng
và sự lên xuống của mực nước biển.
""")

st.divider()

# --- Section 1: Thủy triều là gì ---
st.header("1. Thủy triều là gì?")

col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("""
    **Thủy triều** là hiện tượng mực nước biển dâng lên và hạ xuống một cách có chu kỳ,
    gây ra bởi lực hấp dẫn của **Mặt Trăng** và **Mặt Trời** tác động lên Trái Đất.

    - 🔄 **Chu kỳ bán nhật triều (Semidiurnal):** Hầu hết các vùng biển trải qua **2 lần triều cao**
      và **2 lần triều thấp** mỗi ngày, cách nhau khoảng ~6 giờ 12 phút.
    - 📏 **Biên độ triều:** Là chênh lệch giữa mực nước cao nhất và thấp nhất.
      Biên độ có thể dao động từ vài cm đến hơn 10m tùy vị trí địa lý.
    - ⏱️ **Chu kỳ:** Một chu kỳ triều hoàn chỉnh kéo dài khoảng **12 giờ 25 phút**
      (do Mặt Trăng quay quanh Trái Đất).
    """)

with col2:
    st.markdown("""
    > **Công thức lực triều:**
    >
    > $$F_{tidal} \\propto \\frac{M}{d^3}$$
    >
    > Trong đó:
    > - $M$ = khối lượng thiên thể
    > - $d$ = khoảng cách đến Trái Đất
    >
    > Mặt Trăng gần hơn Mặt Trời ~390 lần,
    > nên dù nhẹ hơn, lực triều của Mặt Trăng
    > **gấp ~2.2 lần** Mặt Trời.
    """)

st.divider()

# --- Section 2: Vai trò của Mặt Trăng ---
st.header("2. Vai trò của Mặt Trăng")

st.markdown("""
Mặt Trăng là **yếu tố chính** gây ra thủy triều. Vị trí tương đối của Mặt Trăng so với Trái Đất
quyết định cường độ và thời điểm triều lên/xuống.
""")

phase_col1, phase_col2 = st.columns(2)

with phase_col1:
    st.markdown("""
    ### 🌕🌑 Triều cường (Spring Tide)

    Xảy ra khi **Mặt Trăng, Trái Đất và Mặt Trời thẳng hàng**:
    - 🌑 **Trăng mới (New Moon):** Mặt Trăng nằm giữa Trái Đất và Mặt Trời
    - 🌕 **Trăng tròn (Full Moon):** Trái Đất nằm giữa Mặt Trăng và Mặt Trời

    → Lực hấp dẫn cộng hưởng → **Biên độ triều lớn nhất**

    Triều cường xảy ra **2 lần mỗi tháng** (khoảng cách ~14 ngày).
    """)

with phase_col2:
    st.markdown("""
    ### 🌓🌗 Triều kém (Neap Tide)

    Xảy ra khi **Mặt Trăng vuông góc với đường nối Trái Đất - Mặt Trời**:
    - 🌓 **Bán nguyệt đầu (First Quarter)**
    - 🌗 **Bán nguyệt cuối (Last Quarter)**

    → Lực hấp dẫn triệt tiêu một phần → **Biên độ triều nhỏ nhất**

    Triều kém cũng xảy ra **2 lần mỗi tháng**, xen kẽ với triều cường.
    """)

st.divider()

# --- Section 3: Chu kỳ triều trong tháng ---
st.header("3. Chu kỳ triều trong tháng")

st.markdown("""
Trong một tháng âm lịch (~29.5 ngày), mực nước triều theo một chu kỳ rõ ràng:
""")

st.markdown("""
| Ngày | Pha Mặt Trăng | Loại triều | Biên độ |
|------|---------------|------------|---------|
| ~Ngày 0 | 🌑 Trăng mới | **Triều cường** | Lớn nhất |
| ~Ngày 7 | 🌓 Bán nguyệt đầu | **Triều kém** | Nhỏ nhất |
| ~Ngày 14 | 🌕 Trăng tròn | **Triều cường** | Lớn nhất |
| ~Ngày 21 | 🌗 Bán nguyệt cuối | **Triều kém** | Nhỏ nhất |
| ~Ngày 29 | 🌑 Trăng mới (lặp lại) | **Triều cường** | Lớn nhất |
""")

st.info("""
💡 **Mẹo đọc biểu đồ polar ở trang Statistic:**
Trong biểu đồ Tab 1, vòng màu bên ngoài thể hiện **pha Mặt Trăng** (đen = trăng mới, trắng = trăng tròn).
Quan sát sẽ thấy biên độ triều (đường cyan) thường **đạt đỉnh** khi vòng ngoài ở mức trắng hoặc đen nhất.
""")

st.divider()

# --- Section 4: Các yếu tố khác ---
st.header("4. Các yếu tố ảnh hưởng khác")

other_col1, other_col2, other_col3 = st.columns(3)

with other_col1:
    st.markdown("""
    ### 🌍 Địa hình
    Hình dạng bờ biển, độ sâu đáy biển,
    và cấu trúc vịnh/cửa sông ảnh hưởng
    lớn đến biên độ triều tại từng vị trí.

    *Ví dụ: Vịnh Fundy (Canada) có biên độ
    triều lên đến **16m** do hình dạng phễu.*
    """)

with other_col2:
    st.markdown("""
    ### 🌬️ Thời tiết
    - **Gió mạnh** có thể đẩy nước vào bờ,
      làm tăng mực nước triều.
    - **Áp suất khí quyển** thấp (bão)
      khiến mực nước dâng cao hơn bình thường
      (**storm surge**).
    """)

with other_col3:
    st.markdown("""
    ### ☀️ Mặt Trời
    Dù lực triều yếu hơn Mặt Trăng,
    Mặt Trời vẫn đóng góp **~46%** tổng
    lực triều. Khi thẳng hàng với Mặt Trăng
    → triều cường. Khi vuông góc → triều kém.
    """)

st.divider()

# --- Section 5: Nguồn dữ liệu ---
st.header("5. Nguồn dữ liệu")

st.markdown("""
- 🌊 **Dữ liệu thủy triều:** [NOAA Tides & Currents](https://tidesandcurrents.noaa.gov/)
  — Cung cấp dữ liệu mực nước quan trắc theo giờ và dự báo triều cao/thấp
  từ hàng trăm trạm đo trên toàn nước Mỹ.
- 🌙 **Dữ liệu Mặt Trăng:** Thư viện [PyEphem](https://rhodesmill.org/pyephem/)
  — Tính toán pha sáng của Mặt Trăng (moon illumination) cho từng ngày.
- 📊 **Trực quan hóa:** Sử dụng [Matplotlib](https://matplotlib.org/) với biểu đồ polar
  để thể hiện tính chất tuần hoàn của thủy triều.
""")

st.divider()

st.caption("Được phát triển bởi nhóm sinh viên — Môn Trực quan hóa Dữ liệu, 2025.")
