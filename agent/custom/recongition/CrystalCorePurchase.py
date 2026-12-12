"""台服每日晶體核心：確認購買數量等於今日剩餘可買數量，才讓流程點「購買」。

同一張截圖讀三個地方互相核對：左下「每日限購 b/30」、中間的數量、右側按鈕上的金額。
任何一項讀不到或對不上都當作未命中，寧可不買也不買錯。
"""

import re

from maa.context import Context
from maa.custom_recognition import CustomRecognition

DAILY_LIMIT = 30
UNIT_PRICE = 140000

# 1280x720 座標。數量的範圍避開兩側的加減按鈕，否則會把「－ 1」讀成「31」。
COUNTER_ROI = [230, 560, 105, 48]
QUANTITY_ROI = [436, 532, 84, 56]
BUY_ROI = [721, 516, 367, 108]


def parse_bought(texts):
    """「0/30」「.1/30」-> 今日已買數量；讀不到回傳 None。"""
    for text in texts:
        match = re.search(rf"(?<!\d)(\d{{1,2}})/{DAILY_LIMIT}(?!\d)", re.sub(r"\s", "", text))
        if match and int(match.group(1)) <= DAILY_LIMIT:
            return int(match.group(1))
    return None


def parse_quantity(texts):
    """數量欄必須剛好是一個數字，夾雜其他字元就不採信。"""
    numbers = [text.strip() for text in texts if text.strip()]
    if len(numbers) == 1 and re.fullmatch(r"\d{1,2}", numbers[0]):
        return int(numbers[0])
    return None


def parse_price(text):
    """「140000購買」-> 140000；不是購買按鈕就回傳 None。"""
    match = re.search(r"(\d[\d,]*)[购購][买買]", re.sub(r"\s", "", text))
    return int(match.group(1).replace(",", "")) if match else None


def quantity_confirmed(bought, quantity, price):
    """數量確定等於今日剩餘可買數量才回傳 True。"""
    if bought is None or price is None:
        return False
    remaining = DAILY_LIMIT - bought
    if remaining < 1:
        return False
    if price == remaining * UNIT_PRICE:
        return True
    # 萬一按鈕上顯示的是單價而不是總價，就必須靠數量欄確認。
    return price == UNIT_PRICE and quantity == remaining


class CrystalCoreQuantityReady(CustomRecognition):
    def _ocr(self, context: Context, image, roi):
        name = "繁中-晶体核心-读取数字"
        result = context.run_recognition(name, image, {name: {
            "recognition": {"type": "OCR", "param": {"roi": roi, "expected": []}}}})
        return list(result.all_results) if result else []

    def analyze(self, context: Context, argv: CustomRecognition.AnalyzeArg):
        try:
            bought = parse_bought([r.text for r in self._ocr(context, argv.image, COUNTER_ROI)])
            quantity = parse_quantity([r.text for r in self._ocr(context, argv.image, QUANTITY_ROI)])
            button = next(((r, price) for r in self._ocr(context, argv.image, BUY_ROI)
                           if (price := parse_price(r.text)) is not None), None)
            price = button[1] if button else None
            ready = quantity_confirmed(bought, quantity, price)
            detail = {"bought": bought, "quantity": quantity, "price": price, "ready": ready}
            print(f"晶體核心購買檢查：{detail}", flush=True)
            if not ready:
                return None
            return CustomRecognition.AnalyzeResult(box=list(button[0].box), detail=detail)
        except Exception as exc:
            print(f"晶體核心購買檢查失敗：{exc}", flush=True)
            return None
