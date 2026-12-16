from decimal import Decimal


def calculate_reduction(amount: Decimal, emission_factor: Decimal) -> Decimal:
    """
    碳核算公式：R = amount * EF
    保留 3 位小数
    """
    if amount <= 0:
        return Decimal("0.000")
    
    # 使用 Decimal 保证精度，四舍五入保留3位
    r = (amount * emission_factor).quantize(Decimal("0.000"))
    return r

def calculate_points(reduction: Decimal) -> int:
    """
    积分公式：P = round(100 * R) + B (先不加上限，B暂设为0)
    """
    p = int(round(100 * float(reduction)))
    return max(0, p) # 防止出现负数