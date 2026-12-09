# Model registry

| Model | Artifact | Evaluation | Use decision |
| --- | --- | --- | --- |
| YOLOv8n TACO six-class v1 | `D:\EIBA\data\weights\taco_yolov8n.pt`, SHA-256 in `VALIDATION_REGISTER.md` | Re-evaluated 2026-12-09: test mAP50 0.1634 on 225 images / 746 instances | Research aid only; always offer human override; no production accuracy claim |
| YOLOv8s TACO v2 | `D:\EIBA\data\weights\taco_yolov8s_v2.pt` | Stored report gives test mAP50 0.1392; matched recheck pending | Retain as an experiment, not selected for citizen use |
| ONNX browser export of v1 | `web/assets/model/taco_yolov8n.onnx` | Python-to-browser parity and field accuracy not established by this audit | Keep as optional suggestion; manual identification is required for first release |

The six classes are material labels, not India's four disposal streams. The current model cannot identify sanitary or special-care waste reliably. Training changes must use validation data; the held-out test set is for audit and final evaluation, never repeated model selection.
