import json

import pandas as pd
import streamlit as st

from modules.charts import render_score_chart
from modules.constants import (
    BOTTLENECK_CRITERIA,
    BOTTLENECK_GROUPS,
    BUSINESS_MODELS,
    GOAL_CRITERIA,
    INITIATIVE_MATURITY,
    INITIATIVE_TYPES,
    PRESSURE_CRITERIA,
    PRESSURE_GROUPS,
    STRATEGIC_GOAL_SUGGESTIONS,
)
from modules.data_store import (
    empty_project,
    load_sample_project,
    normalize_project,
    project_to_json_bytes,
    save_project,
)
from modules.report_generator import build_excel, build_word_report
from modules.scoring import names, rank_items
from modules.strategic_logic import build_logic_statement, build_vision, strategic_matrix
from modules.validation import can_export, completion_status, validate_project


st.set_page_config(
    page_title="Bước 1 - Chuyển đổi kép",
    layout="wide",
)


def ensure_state():
    if "project" not in st.session_state:
        st.session_state.project = empty_project()
    if "last_saved_path" not in st.session_state:
        st.session_state.last_saved_path = ""


def score_columns(criteria):
    return {
        criterion: st.column_config.NumberColumn(
            criterion,
            min_value=1,
            max_value=3,
            step=1,
            help="1 = thấp, 2 = trung bình, 3 = cao",
        )
        for criterion in criteria
    }


def table_editor(rows, columns, key, column_config=None):
    df = pd.DataFrame(rows)
    for column in columns:
        if column not in df.columns:
            df[column] = ""
    df = df[columns]
    edited = st.data_editor(
        df,
        key=key,
        use_container_width=True,
        num_rows="dynamic",
        hide_index=True,
        column_config=column_config or {},
    )
    return edited.to_dict("records")


def metric_list(title, rows, name_key):
    st.markdown(f"**{title}**")
    if not rows:
        st.info("Chưa có dữ liệu.")
        return
    for idx, row in enumerate(rows, start=1):
        score = row.get("Tong diem", 0)
        st.write(f"{idx}. {row.get(name_key, '')} - {score} điểm")


def compute_outputs(project):
    ranked_pressures = rank_items(project.get("pressures", []), PRESSURE_CRITERIA, "Ap luc")
    ranked_goals = rank_items(project.get("goals", []), GOAL_CRITERIA, "Muc tieu")
    ranked_bottlenecks = rank_items(project.get("bottlenecks", []), BOTTLENECK_CRITERIA, "Diem nghen")

    top_pressures = ranked_pressures[:3]
    top_pressure = ranked_pressures[0] if ranked_pressures else {}
    top_goals = ranked_goals[:3]
    top_bottlenecks = ranked_bottlenecks[:3]
    top_bottleneck = ranked_bottlenecks[0] if ranked_bottlenecks else {}

    logic_draft = build_logic_statement(
        top_pressure,
        top_goals,
        top_bottleneck,
        project.get("initiatives", []),
    )
    logic_statement = project.get("edited_logic_statement") or logic_draft

    next_step_hint = project.get("next_step_hint") or (
        "Sử dụng kết luận Bước 1 làm neo chiến lược để chuyển sang Bước 2: xác định mục tiêu chuyển đổi kép cụ thể."
    )

    matrix = strategic_matrix(
        top_pressure,
        top_goals,
        top_bottleneck,
        project.get("initiatives", []),
        logic_statement,
        next_step_hint,
    )

    vision_draft = build_vision(
        top_pressure,
        top_goals,
        top_bottlenecks,
        project.get("priority_scope", ""),
    )
    vision = project.get("edited_vision") or vision_draft

    return {
        "ranked_pressures": ranked_pressures,
        "ranked_goals": ranked_goals,
        "ranked_bottlenecks": ranked_bottlenecks,
        "top_pressures": top_pressures,
        "top_goals": top_goals,
        "top_bottlenecks": top_bottlenecks,
        "matrix": matrix,
        "logic_draft": logic_draft,
        "logic_statement": logic_statement,
        "vision_draft": vision_draft,
        "vision": vision,
    }


def build_export_project(project, outputs):
    return {
        **project,
        "ranked_pressures": outputs["ranked_pressures"],
        "ranked_goals": outputs["ranked_goals"],
        "ranked_bottlenecks": outputs["ranked_bottlenecks"],
        "matrix": outputs["matrix"],
        "vision": outputs["vision"],
    }


ensure_state()
project = st.session_state.project
outputs = compute_outputs(project)
warnings = validate_project(project)
checks, progress = completion_status(project)

st.title("Công cụ Bước 1 - Phân tích bối cảnh chiến lược và hình thành tầm nhìn chuyển đổi kép")
st.caption(
    "Ứng dụng hỗ trợ doanh nghiệp và nhóm tư vấn đi theo logic: áp lực thay đổi bên ngoài → "
    "mục tiêu ưu tiên → điểm nghẽn nội bộ → sáng kiến xanh/số hiện có → ma trận kết luận chiến lược → "
    "tầm nhìn chuyển đổi kép."
)

with st.sidebar:
    st.header("Điều hướng A-H")
    st.progress(progress, text=f"Hoàn thành khoảng {int(progress * 100)}%")
    for label, done in checks.items():
        st.write(("✓ " if done else "• ") + label)

    st.divider()
    if st.button("Tải dữ liệu mẫu", use_container_width=True):
        try:
            st.session_state.project = load_sample_project()
            st.success("Đã tải dữ liệu mẫu.")
            st.rerun()
        except Exception:
            st.error("Không tải được dữ liệu mẫu. Vui lòng kiểm tra file data/sample_data.json.")

    uploaded_file = st.file_uploader("Tải file dữ liệu JSON đã lưu", type=["json"])
    if uploaded_file is not None and st.button("Nạp file JSON", use_container_width=True):
        try:
            uploaded_data = json.loads(uploaded_file.getvalue().decode("utf-8"))
            st.session_state.project = normalize_project(uploaded_data)
            st.success("Đã tải dữ liệu từ file JSON.")
            st.rerun()
        except Exception:
            st.error("Không đọc được file JSON. Vui lòng kiểm tra lại định dạng file.")

    if st.button("Lưu dữ liệu vào thư mục outputs", use_container_width=True):
        try:
            saved_path = save_project(project)
            st.session_state.last_saved_path = str(saved_path)
            st.success(f"Đã lưu dữ liệu: {saved_path}")
        except Exception:
            st.error("Không lưu được dữ liệu. Vui lòng kiểm tra quyền ghi vào thư mục outputs.")

    st.download_button(
        "Tải dữ liệu JSON",
        data=project_to_json_bytes(project),
        file_name="du_lieu_buoc_1.json",
        mime="application/json",
        use_container_width=True,
    )

    if st.button("Tạo lại dữ liệu trống", use_container_width=True):
        st.session_state.project = empty_project()
        st.rerun()

if warnings:
    with st.expander("Cảnh báo dữ liệu cần hoàn thiện", expanded=True):
        for warning in warnings:
            st.warning(warning)

tab_a, tab_b, tab_c, tab_d, tab_e, tab_f, tab_g, tab_h, tab_dash = st.tabs(
    [
        "A. Doanh nghiệp",
        "B. Mô hình",
        "C. Áp lực",
        "D. Mục tiêu",
        "E. Điểm nghẽn",
        "F. Sáng kiến",
        "G. Ma trận",
        "H. Tầm nhìn",
        "Dashboard & Xuất file",
    ]
)

with tab_a:
    st.subheader("A. Thông tin cơ bản về doanh nghiệp")
    col1, col2 = st.columns(2)
    with col1:
        project["company"]["Tên doanh nghiệp"] = st.text_input(
            "Tên doanh nghiệp", project["company"].get("Tên doanh nghiệp", "")
        )
        project["company"]["Ngành/lĩnh vực chính"] = st.text_input(
            "Ngành/lĩnh vực chính", project["company"].get("Ngành/lĩnh vực chính", "")
        )
        project["company"]["Địa điểm/nhà máy chính"] = st.text_input(
            "Địa điểm/nhà máy chính", project["company"].get("Địa điểm/nhà máy chính", "")
        )
        project["company"]["Số lao động"] = st.text_input(
            "Số lao động", project["company"].get("Số lao động", "")
        )
    with col2:
        project["company"]["Số nhà máy/xưởng"] = st.text_input(
            "Số nhà máy/xưởng", project["company"].get("Số nhà máy/xưởng", "")
        )
        project["company"]["Sản phẩm chính"] = st.text_input(
            "Sản phẩm chính", project["company"].get("Sản phẩm chính", "")
        )
        project["company"]["Thị trường chính"] = st.text_input(
            "Thị trường chính", project["company"].get("Thị trường chính", "")
        )
        project["company"]["Ghi chú đặc điểm nổi bật"] = st.text_area(
            "Ghi chú đặc điểm nổi bật",
            project["company"].get("Ghi chú đặc điểm nổi bật", ""),
            height=90,
        )

with tab_b:
    st.subheader("B. Mô hình kinh doanh hiện tại")
    current_model = project["business_model"].get("Mô hình kinh doanh chủ yếu", BUSINESS_MODELS[0])
    project["business_model"]["Mô hình kinh doanh chủ yếu"] = st.selectbox(
        "Mô hình kinh doanh chủ yếu",
        BUSINESS_MODELS,
        index=BUSINESS_MODELS.index(current_model) if current_model in BUSINESS_MODELS else 0,
    )
    project["business_model"]["Khách hàng/nhóm khách hàng chính"] = st.text_input(
        "Khách hàng/nhóm khách hàng chính",
        project["business_model"].get("Khách hàng/nhóm khách hàng chính", ""),
    )
    project["business_model"]["Vai trò trong chuỗi giá trị"] = st.text_area(
        "Vai trò trong chuỗi giá trị",
        project["business_model"].get("Vai trò trong chuỗi giá trị", ""),
        height=90,
    )
    project["business_model"]["Có nhà máy mẫu / nhiều đơn vị sản xuất / supplier network không?"] = st.text_area(
        "Có nhà máy mẫu / nhiều đơn vị sản xuất / supplier network không?",
        project["business_model"].get("Có nhà máy mẫu / nhiều đơn vị sản xuất / supplier network không?", ""),
        height=90,
    )
    project["business_model"]["Ghi chú đặc điểm mô hình"] = st.text_area(
        "Ghi chú đặc điểm mô hình",
        project["business_model"].get("Ghi chú đặc điểm mô hình", ""),
        height=90,
    )

with tab_c:
    st.subheader("C. Áp lực thay đổi chính")
    st.write("Liệt kê áp lực, phân loại áp lực gốc/biểu hiện, sau đó chấm điểm 1-3 theo từng tiêu chí.")
    pressure_columns = [
        "Ap luc",
        "Nhom ap luc",
        "Anh huong den khia canh nao",
        "Goc hay bieu hien",
        *PRESSURE_CRITERIA,
        "Ghi chu",
    ]
    project["pressures"] = table_editor(
        project.get("pressures", []),
        pressure_columns,
        "pressure_editor",
        {
            "Nhom ap luc": st.column_config.SelectboxColumn("Nhóm áp lực", options=PRESSURE_GROUPS),
            "Goc hay bieu hien": st.column_config.SelectboxColumn("Gốc hay biểu hiện", options=["Gốc", "Biểu hiện"]),
            **score_columns(PRESSURE_CRITERIA),
        },
    )
    outputs = compute_outputs(project)
    metric_list("Top 3 áp lực thay đổi", outputs["top_pressures"], "Ap luc")

with tab_d:
    st.subheader("D. Định hướng phát triển và mục tiêu ưu tiên")
    st.write("Chấm điểm để chọn 2-3 mục tiêu ưu tiên trong 2-3 năm tới.")
    goal_columns = ["Muc tieu", "Mo ta", *GOAL_CRITERIA, "Ghi chu"]
    project["goals"] = table_editor(
        project.get("goals", []),
        goal_columns,
        "goal_editor",
        {
            "Muc tieu": st.column_config.SelectboxColumn(
                "Mục tiêu", options=STRATEGIC_GOAL_SUGGESTIONS, required=False
            ),
            **score_columns(GOAL_CRITERIA),
        },
    )
    outputs = compute_outputs(project)
    metric_list("Top 2-3 mục tiêu ưu tiên", outputs["top_goals"], "Muc tieu")

with tab_e:
    st.subheader("E. Điểm nghẽn nội bộ")
    st.write("Xác định hạn chế nội tại đang cản trở mục tiêu ưu tiên, rồi chấm điểm để tìm điểm nghẽn nổi bật.")
    goal_options = names(outputs["top_goals"], "Muc tieu") or names(project.get("goals", []), "Muc tieu")
    bottleneck_columns = [
        "Diem nghen",
        "Nhom diem nghen",
        "Goc hay thu cap",
        "Muc tieu bi can tro",
        *BOTTLENECK_CRITERIA,
        "Ghi chu",
    ]
    project["bottlenecks"] = table_editor(
        project.get("bottlenecks", []),
        bottleneck_columns,
        "bottleneck_editor",
        {
            "Nhom diem nghen": st.column_config.SelectboxColumn("Nhóm điểm nghẽn", options=BOTTLENECK_GROUPS),
            "Goc hay thu cap": st.column_config.SelectboxColumn("Gốc hay thứ cấp", options=["Gốc", "Thứ cấp"]),
            "Muc tieu bi can tro": st.column_config.SelectboxColumn(
                "Mục tiêu bị cản trở", options=goal_options or [""], required=False
            ),
            **score_columns(BOTTLENECK_CRITERIA),
        },
    )
    outputs = compute_outputs(project)
    metric_list("Top 3 điểm nghẽn nội bộ", outputs["top_bottlenecks"], "Diem nghen")

with tab_f:
    st.subheader("F. Sáng kiến xanh và số hiện có")
    st.write("Mỗi sáng kiến cần được liên kết với áp lực, mục tiêu và điểm nghẽn tương ứng.")
    pressure_options = names(outputs["top_pressures"], "Ap luc") or names(project.get("pressures", []), "Ap luc")
    bottleneck_options = names(outputs["top_bottlenecks"], "Diem nghen") or names(project.get("bottlenecks", []), "Diem nghen")
    initiative_columns = [
        "Sang kien",
        "Nhom",
        "Dang phuc vu ap luc nao",
        "Dang ho tro muc tieu nao",
        "Da xu ly diem nghen nao",
        "Danh gia so bo",
        "Ghi chu",
    ]
    project["initiatives"] = table_editor(
        project.get("initiatives", []),
        initiative_columns,
        "initiative_editor",
        {
            "Nhom": st.column_config.SelectboxColumn("Nhóm", options=INITIATIVE_TYPES),
            "Dang phuc vu ap luc nao": st.column_config.SelectboxColumn(
                "Đang phục vụ áp lực nào", options=pressure_options or [""], required=False
            ),
            "Dang ho tro muc tieu nao": st.column_config.SelectboxColumn(
                "Đang hỗ trợ mục tiêu nào", options=goal_options or [""], required=False
            ),
            "Da xu ly diem nghen nao": st.column_config.SelectboxColumn(
                "Đã xử lý điểm nghẽn nào", options=bottleneck_options or [""], required=False
            ),
            "Danh gia so bo": st.column_config.SelectboxColumn("Đánh giá sơ bộ", options=INITIATIVE_MATURITY),
        },
    )

with tab_g:
    st.subheader("G. Ma trận kết luận chiến lược")
    st.write("Ma trận được tạo tự động từ dữ liệu C/D/E/F. Nhóm tư vấn có thể chỉnh câu logic trước khi xuất.")
    project["next_step_hint"] = st.text_area(
        "Hàm ý cho bước tiếp theo",
        project.get("next_step_hint", ""),
        placeholder="Ví dụ: Tập trung xác định mục tiêu chuyển đổi kép cụ thể cho dữ liệu, năng lượng và báo cáo ESG.",
        height=90,
    )
    project["edited_logic_statement"] = st.text_area(
        "Câu logic chiến lược",
        project.get("edited_logic_statement") or outputs["logic_draft"],
        height=160,
    )
    outputs = compute_outputs(project)
    st.dataframe(pd.DataFrame(outputs["matrix"]), use_container_width=True, hide_index=True)

with tab_h:
    st.subheader("H. Tầm nhìn chuyển đổi kép")
    project["priority_scope"] = st.text_area(
        "Phạm vi ưu tiên cho bước tiếp theo",
        project.get("priority_scope", ""),
        placeholder="Ví dụ: nền dữ liệu và KPI cốt lõi; kiểm soát điểm nóng tài nguyên - chi phí; minh bạch báo cáo ESG.",
        height=90,
    )
    project["edited_vision"] = st.text_area(
        "Câu tầm nhìn chuyển đổi kép",
        project.get("edited_vision") or outputs["vision_draft"],
        height=200,
    )
    outputs = compute_outputs(project)

with tab_dash:
    st.subheader("Dashboard tổng hợp và xuất file")
    outputs = compute_outputs(project)
    export_project = build_export_project(project, outputs)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Số áp lực", len([p for p in project.get("pressures", []) if str(p.get("Ap luc", "")).strip()]))
        metric_list("Top áp lực", outputs["top_pressures"], "Ap luc")
    with col2:
        st.metric("Số mục tiêu", len([g for g in project.get("goals", []) if str(g.get("Muc tieu", "")).strip()]))
        metric_list("Top mục tiêu", outputs["top_goals"], "Muc tieu")
    with col3:
        st.metric("Số điểm nghẽn", len([b for b in project.get("bottlenecks", []) if str(b.get("Diem nghen", "")).strip()]))
        metric_list("Top điểm nghẽn", outputs["top_bottlenecks"], "Diem nghen")

    st.divider()
    chart_col1, chart_col2, chart_col3 = st.columns(3)
    with chart_col1:
        render_score_chart(outputs["ranked_pressures"], "Ap luc", "Điểm áp lực")
    with chart_col2:
        render_score_chart(outputs["ranked_goals"], "Muc tieu", "Điểm mục tiêu")
    with chart_col3:
        render_score_chart(outputs["ranked_bottlenecks"], "Diem nghen", "Điểm nghẽn")

    st.divider()
    st.markdown("**Ma trận liên kết sáng kiến hiện có**")
    if project.get("initiatives"):
        st.dataframe(pd.DataFrame(project["initiatives"]), use_container_width=True, hide_index=True)
    else:
        st.info("Chưa có sáng kiến xanh/số.")

    st.markdown("**Xuất báo cáo**")
    if not can_export(project):
        st.warning("Chưa có dữ liệu để xuất báo cáo. Vui lòng nhập ít nhất 1 áp lực, 1 mục tiêu và 1 điểm nghẽn.")
    else:
        try:
            excel_bytes = build_excel(export_project)
            st.download_button(
                "Xuất Excel",
                data=excel_bytes,
                file_name="buoc_1_phan_tich_chien_luoc_chuyen_doi_kep.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                type="primary",
            )
        except Exception:
            st.error("Không tạo được file Excel. Vui lòng kiểm tra dữ liệu và cài lại thư viện bằng requirements.txt.")

        try:
            word_bytes = build_word_report(export_project)
            st.download_button(
                "Xuất báo cáo Word",
                data=word_bytes,
                file_name="bao_cao_buoc_1_chuyen_doi_kep.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        except Exception:
            st.error("Không tạo được file Word. Vui lòng kiểm tra dữ liệu và cài lại thư viện bằng requirements.txt.")

st.session_state.project = project
