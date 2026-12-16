#!/usr/bin/env python3
"""ตัวช่วยคำนวณสถิติพื้นฐานสำหรับบทที่ 4 ของโครงงาน (ใช้ไลบรารีมาตรฐานของ Python เท่านั้น)

หลักการ: ห้ามคำนวณตัวเลขในหัวหรือ "ประมาณ" ให้ป้อนข้อมูลดิบจริงแล้วให้สคริปต์คำนวณเสมอ

ตัวอย่างการใช้งาน (รันด้วย python3 -I stats_helper.py ...):
  describe 4 5 3 4 5 4          -> n, ค่าเฉลี่ย, S.D., ร้อยละของค่าเฉลี่ย, เกณฑ์แปลผล
  level 3.82                    -> แปลผลค่าเฉลี่ย (ช่วงกว้าง 0.50 และ 0.80)
  percent 17 20                 -> ร้อยละ (17 จาก 20)
  e1e2 --during 35 38 ... --post 50 48 ... --during-full 40 --post-full 60
  ei --pre 12 10 ... --post 40 38 ... --full 60
  ttest --a 50 48 52 ... --b 34 36 ... [--paired]

หมายเหตุ: S.D. ที่รายงานคือ S.D. ของกลุ่มตัวอย่าง (หาร n-1)
"""
import argparse
import math
import statistics
import sys


def mean_sd(xs):
    n = len(xs)
    if n == 0:
        raise ValueError("ไม่มีข้อมูล")
    m = sum(xs) / n
    sd = statistics.stdev(xs) if n > 1 else 0.0
    return n, m, sd


def level_05(m):
    """เกณฑ์แปลผลค่าเฉลี่ย 5 ระดับ ช่วงกว้าง 0.50 (ที่นิยมในงานวิจัยไทย) — แปลผลจากค่าที่ปัดเป็นทศนิยม 2 ตำแหน่ง"""
    m = round(m + 1e-9, 2)
    if m >= 4.51:
        return "มากที่สุด"
    if m >= 3.51:
        return "มาก"
    if m >= 2.51:
        return "ปานกลาง"
    if m >= 1.51:
        return "น้อย"
    return "น้อยที่สุด"


def level_08(m):
    """เกณฑ์แปลผลแบบอันตรภาคชั้น (5-1)/5 = 0.80"""
    m = round(m + 1e-9, 2)
    if m >= 4.21:
        return "มากที่สุด"
    if m >= 3.41:
        return "มาก"
    if m >= 2.61:
        return "ปานกลาง"
    if m >= 1.81:
        return "น้อย"
    return "น้อยที่สุด"


def cmd_describe(a):
    n, m, sd = mean_sd(a.values)
    print(f"n = {n}")
    print(f"ค่าเฉลี่ย (X̄) = {m:.2f}")
    print(f"S.D. = {sd:.2f}")
    if a.full:
        print(f"ร้อยละของค่าเฉลี่ย = {m / a.full * 100:.2f}")
    print(f"ต่ำสุด = {min(a.values)}  สูงสุด = {max(a.values)}")
    print(f"แปลผล (ช่วงกว้าง 0.50) = {level_05(m)}")
    print(f"แปลผล (ช่วงกว้าง 0.80) = {level_08(m)}")


def cmd_level(a):
    print(f"ช่วงกว้าง 0.50: {level_05(a.mean)}")
    print(f"ช่วงกว้าง 0.80: {level_08(a.mean)}")


def cmd_percent(a):
    print(f"ร้อยละ = {a.part / a.whole * 100:.2f}")


def cmd_e1e2(a):
    n1, m1, _ = mean_sd(a.during)
    n2, m2, _ = mean_sd(a.post)
    e1 = m1 / a.during_full * 100
    e2 = m2 / a.post_full * 100
    print(f"E1 = {e1:.2f}   E2 = {e2:.2f}   (E1/E2 = {e1:.2f}/{e2:.2f})")


def cmd_ei(a):
    if len(a.pre) != len(a.post):
        sys.exit("จำนวนคะแนนก่อน/หลังต้องเท่ากัน (จับคู่รายคน)")
    n = len(a.pre)
    sp, sq = sum(a.pre), sum(a.post)
    denom = a.full * n - sp
    if denom == 0:
        sys.exit("ตัวหารเป็นศูนย์: ทุกคนได้คะแนนเต็มตั้งแต่ก่อนเรียน")
    ei = (sq - sp) / denom
    print(f"E.I. = (ผลรวมหลัง {sq} - ผลรวมก่อน {sp}) / ({a.full} x {n} - {sp}) = {ei:.4f}")
    print(f"ความก้าวหน้า = ร้อยละ {ei * 100:.2f}")


def cmd_ttest(a):
    x, y = a.a, a.b
    if a.paired:
        if len(x) != len(y):
            sys.exit("paired t-test ต้องมีจำนวนข้อมูลเท่ากัน")
        d = [i - j for i, j in zip(x, y)]
        n, md, sd = mean_sd(d)
        t = md / (sd / math.sqrt(n))
        df = n - 1
        kind = "paired t-test"
    else:
        n1, m1, s1 = mean_sd(x)
        n2, m2, s2 = mean_sd(y)
        v1, v2 = s1**2 / n1, s2**2 / n2
        t = (m1 - m2) / math.sqrt(v1 + v2)
        df = (v1 + v2) ** 2 / (v1**2 / (n1 - 1) + v2**2 / (n2 - 1))  # Welch
        kind = "independent t-test (Welch)"
    print(f"{kind}: t = {t:.3f}, df = {df:.2f}")
    try:
        from scipy import stats  # type: ignore

        p = 2 * stats.t.sf(abs(t), df)
        print(f"p (สองทาง) = {p:.4f}")
    except Exception:
        print("ไม่พบ scipy: เทียบ t กับค่าวิกฤตจากตาราง t หรือใช้ซอฟต์แวร์สถิติหาค่า p")
    print("หมายเหตุ: ตรวจเงื่อนไข (ขนาดตัวอย่าง การแจกแจง ความเป็นอิสระ) ก่อนรายงานเสมอ")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    d = sub.add_parser("describe")
    d.add_argument("values", nargs="+", type=float)
    d.add_argument("--full", type=float, help="คะแนนเต็ม (ถ้าต้องการร้อยละ)")
    d.set_defaults(f=cmd_describe)

    l = sub.add_parser("level")
    l.add_argument("mean", type=float)
    l.set_defaults(f=cmd_level)

    pc = sub.add_parser("percent")
    pc.add_argument("part", type=float)
    pc.add_argument("whole", type=float)
    pc.set_defaults(f=cmd_percent)

    e = sub.add_parser("e1e2")
    e.add_argument("--during", nargs="+", type=float, required=True)
    e.add_argument("--post", nargs="+", type=float, required=True)
    e.add_argument("--during-full", type=float, required=True)
    e.add_argument("--post-full", type=float, required=True)
    e.set_defaults(f=cmd_e1e2)

    ei = sub.add_parser("ei")
    ei.add_argument("--pre", nargs="+", type=float, required=True)
    ei.add_argument("--post", nargs="+", type=float, required=True)
    ei.add_argument("--full", type=float, required=True)
    ei.set_defaults(f=cmd_ei)

    t = sub.add_parser("ttest")
    t.add_argument("--a", nargs="+", type=float, required=True)
    t.add_argument("--b", nargs="+", type=float, required=True)
    t.add_argument("--paired", action="store_true")
    t.set_defaults(f=cmd_ttest)

    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
