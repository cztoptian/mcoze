from apps.api.routes.custome_route import new_router
from paddleocr import PaddleOCR

router = new_router()


@router.get("/", name="OCR识别")
async def get_ocr_output(query: str):
    ocr = PaddleOCR(
        use_doc_orientation_classify=False,
        use_doc_unwarping=False,
        use_textline_orientation=False
    )
    result = ocr.predict(input=query)
    return result[0].json if result else {}
