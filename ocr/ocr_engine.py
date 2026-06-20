import os
from typing import List, Dict, Any, Optional, Tuple
from abc import ABC, abstractmethod
from pathlib import Path
import logging
from config import OCR_ENGINE, OCR_LANG
from utils.helpers import is_image_file, is_pdf_file, read_file_bytes

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class BaseOCREngine(ABC):
    @abstractmethod
    def recognize(self, image_path: str) -> List[Dict[str, Any]]:
        pass

    @abstractmethod
    def recognize_text(self, image_path: str) -> str:
        pass


class PaddleOCREngine(BaseOCREngine):
    _instance = None
    _ocr = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self):
        try:
            from paddleocr import PaddleOCR
            self._ocr = PaddleOCR(
                use_angle_cls=True,
                lang=OCR_LANG,
                show_log=False
            )
            logger.info("PaddleOCR初始化成功")
        except ImportError:
            logger.warning("PaddleOCR未安装，将使用Mock模式")
            self._ocr = None
        except Exception as e:
            logger.warning(f"PaddleOCR初始化失败: {e}，将使用Mock模式")
            self._ocr = None

    def recognize(self, image_path: str) -> List[Dict[str, Any]]:
        if self._ocr is None:
            return self._mock_recognize(image_path)

        try:
            result = self._ocr.ocr(image_path, cls=True)
            extracted = []
            for line in result:
                for word_info in line:
                    text = word_info[1][0]
                    confidence = word_info[1][1]
                    position = word_info[0]
                    extracted.append({
                        "text": text,
                        "confidence": confidence,
                        "position": position
                    })
            return extracted
        except Exception as e:
            logger.error(f"OCR识别失败: {e}")
            return []

    def recognize_text(self, image_path: str) -> str:
        results = self.recognize(image_path)
        return "\n".join([r["text"] for r in results])

    def _mock_recognize(self, image_path: str) -> List[Dict[str, Any]]:
        mock_data = {
            "白细胞计数": "6.5",
            "WBC": "6.5",
            "红细胞计数": "4.8",
            "RBC": "4.8",
            "血红蛋白": "145",
            "HGB": "145",
            "血小板计数": "220",
            "PLT": "220",
            "淋巴细胞比率": "35",
            "LYM%": "35",
            "中性粒细胞比率": "60",
            "NEU%": "60",
            "空腹血糖": "5.6",
            "GLU": "5.6",
            "血糖": "5.6",
            "总胆固醇": "4.8",
            "TC": "4.8",
            "甘油三酯": "1.5",
            "TG": "1.5",
            "高密度脂蛋白": "1.2",
            "HDL": "1.2",
            "低密度脂蛋白": "2.8",
            "LDL": "2.8",
            "谷丙转氨酶": "35",
            "ALT": "35",
            "谷草转氨酶": "28",
            "AST": "28",
            "肌酐": "75",
            "CRE": "75",
            "尿素氮": "5.2",
            "BUN": "5.2",
            "尿酸": "320",
            "UA": "320",
            "收缩压": "125",
            "SBP": "125",
            "舒张压": "82",
            "DBP": "82",
            "血压": "125/82",
            "心率": "72",
            "HR": "72",
            "体温": "36.5",
            "TEMP": "36.5",
            "身高": "175",
            "HEIGHT": "175",
            "体重": "70",
            "WEIGHT": "70",
            "尿蛋白": "阴性",
            "PRO": "阴性",
            "尿糖": "阴性",
            "尿红细胞": "2",
            "ERY": "2",
            "尿白细胞": "3",
            "LEU": "3",
            "×10⁹/L": "",
            "×10¹²/L": "",
            "g/L": "",
            "%": "",
            "mmol/L": "",
            "U/L": "",
            "μmol/L": "",
            "mmHg": "",
            "cm": "",
            "kg": "",
            "℃": "",
            "参考值": "",
            "参考范围": "",
            "检验项目": "",
            "结果": "",
            "单位": "",
            "医院": "XX市人民医院",
            "检验报告单": "",
            "体检报告": "",
            "姓名": "张三",
            "性别": "男",
            "年龄": "35",
            "科别": "体检中心",
            "送检日期": "2024-01-15",
            "报告日期": "2024-01-16",
            "血常规": "",
            "尿常规": "",
            "生化检验": "",
        }

        results = []
        for k, v in mock_data.items():
            results.append({
                "text": k + (f": {v}" if v else k),
                "confidence": 0.95,
                "position": [[0, 0], [100, 0], [100, 30], [0, 30]]
            })
        return results


class TesseractEngine(BaseOCREngine):
    def __init__(self):
        self._tesseract_cmd = None
        try:
            import pytesseract
            self._tesseract_cmd = pytesseract
            logger.info("Tesseract初始化成功")
        except ImportError:
            logger.warning("pytesseract未安装")

    def recognize(self, image_path: str) -> List[Dict[str, Any]]:
        if self._tesseract_cmd is None:
            return []
        try:
            from PIL import Image
            img = Image.open(image_path)
            text = self._tesseract_cmd.image_to_string(img, lang='chi_sim+eng')
            lines = text.split('\n')
            results = []
            for i, line in enumerate(lines):
                if line.strip():
                    results.append({
                        "text": line.strip(),
                        "confidence": 0.8,
                        "position": [[0, i*30], [200, i*30], [200, (i+1)*30], [0, (i+1)*30]]
                    })
            return results
        except Exception as e:
            logger.error(f"Tesseract识别失败: {e}")
            return []

    def recognize_text(self, image_path: str) -> str:
        results = self.recognize(image_path)
        return "\n".join([r["text"] for r in results])


class OCREngine:
    _engine = None

    @classmethod
    def get_engine(cls) -> BaseOCREngine:
        if cls._engine is None:
            if OCR_ENGINE == "paddleocr":
                cls._engine = PaddleOCREngine()
            elif OCR_ENGINE == "tesseract":
                cls._engine = TesseractEngine()
            else:
                cls._engine = PaddleOCREngine()
        return cls._engine

    @classmethod
    def recognize(cls, file_path: str) -> List[Dict[str, Any]]:
        if is_pdf_file(file_path):
            return cls._recognize_pdf(file_path)
        return cls.get_engine().recognize(file_path)

    @classmethod
    def recognize_text(cls, file_path: str) -> str:
        if is_pdf_file(file_path):
            results = cls._recognize_pdf(file_path)
            return "\n".join([r["text"] for r in results])
        return cls.get_engine().recognize_text(file_path)

    @classmethod
    def _recognize_pdf(cls, pdf_path: str) -> List[Dict[str, Any]]:
        try:
            import fitz
            doc = fitz.open(pdf_path)
            all_results = []
            for page_num in range(len(doc)):
                page = doc[page_num]
                pix = page.get_pixmap()
                import tempfile
                with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp:
                    pix.save(tmp.name)
                    results = cls.get_engine().recognize(tmp.name)
                    all_results.extend(results)
                    os.unlink(tmp.name)
            doc.close()
            return all_results
        except ImportError:
            logger.warning("PyMuPDF未安装，无法处理PDF文件")
            return cls.get_engine().recognize(pdf_path)
        except Exception as e:
            logger.error(f"PDF处理失败: {e}")
            return []
