# Project Documentation Index

This folder contains the CMPE 295A/295B deliverables for Oprina, along with
the scripts used to generate them. Quick index below.

## Final Deliverables

| File | What it is |
|---|---|
| `Oprina_Project_Report_Draft1.docx` / `.pdf` | Final CMPE 295B project report |
| `G06 Abstract.pdf` | Standalone project abstract (separate Canvas submission) |
| `Oprina-Multi-Agent-Conversational-AI-Platform.pptx` | Project presentation deck |

## Workbook Deliverables (CMPE 295A / 295B milestones)

| File | What it is |
|---|---|
| `CMPE 295A - Workbook 1  (1).pdf` | Workbook 1 (Semester A) |
| `Workbook1_SemesterB_PERT.docx` | Workbook 1 PERT chart, Semester B |
| `Workbook2_Final.docx` / `.pdf` | Workbook 2 (Semester B) |
| `Workbook2_Draft_Sections.md` / `.pdf` / `_render.html` | Workbook 2 drafting working files |
| `Workbook2_Presentation_Draft.md` / `_Final.pptx` | Workbook 2 presentation |
| `Workbook2_Template_Filled.docx` | Filled workbook template |
| `Workbook2_Figure_Placement_Guide.md`, `Workbook2_Text_Paste_Order.md` | Working notes for assembling Workbook 2 |

## Supporting Docs

| File | What it is |
|---|---|
| `How_I_Ran_Oprina_Locally.md` | Local setup/run notes |
| `UI_Demo_Speak_And_Type.md`, `UI_UX_Demo_Script.md` | Demo scripts used for workbook/report screenshots |

## Build Scripts

These Python scripts (prefixed `_`) are the source of truth for the generated
report/abstract/diagram files above — re-run them to regenerate a file after
editing its content, rather than hand-editing the generated docx/pdf directly.

| Script | Generates |
|---|---|
| `_build_project_report.py` | `Oprina_Project_Report_Draft1.docx` |
| `_build_project_report_pdf.py` | `Oprina_Project_Report_Draft1.pdf` |
| `_build_abstract_pdf.py` | `G06 Abstract.pdf` |
| `_fill_workbook_template.py` | `Workbook2_Template_Filled.docx` |
| `_make_workbook2_presentation.py` | `Workbook2_Presentation_Final.pptx` |
| `_md_to_pdf.py` | Markdown → PDF renderer used by the other scripts |
| `_make_design_diagrams.py`, `_make_evaluation_charts.py`, `_make_evaluation_methodology_diagrams.py`, `_make_results_discussion_diagrams.py`, `_make_schedule_charts.py` | Figures in `images/` |
| `_seed_demo_calendar_events.py` | Seeds demo Calendar events for UI screenshots |

## `images/`

Figures used across the report, workbooks, and poster — architecture
diagrams, evaluation charts, and UI screenshots. See `oprina/eval/README.md`
for how the evaluation chart data itself was produced.
