import ast
import math
import operator

import streamlit as st

# ---------- Evaluator aman (tanpa eval) ----------
BIN_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}
UNARY_OPS = {ast.UAdd: operator.pos, ast.USub: operator.neg}
FUNCS = {
    "sqrt": math.sqrt,
    "sin": lambda x: math.sin(math.radians(x)),
    "cos": lambda x: math.cos(math.radians(x)),
    "tan": lambda x: math.tan(math.radians(x)),
    "log": math.log10,
    "ln": math.log,
    "exp": math.exp,
    "abs": abs,
    "factorial": math.factorial,
}
CONSTS = {"pi": math.pi, "e": math.e}


def _eval(node):
    if isinstance(node, ast.Expression):
        return _eval(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.Name) and node.id in CONSTS:
        return CONSTS[node.id]
    if isinstance(node, ast.UnaryOp) and type(node.op) in UNARY_OPS:
        return UNARY_OPS[type(node.op)](_eval(node.operand))
    if isinstance(node, ast.BinOp) and type(node.op) in BIN_OPS:
        a, b = _eval(node.left), _eval(node.right)
        if isinstance(node.op, ast.Pow) and abs(b) > 10000:
            raise ValueError("Pangkat terlalu besar")
        return BIN_OPS[type(node.op)](a, b)
    if (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id in FUNCS
        and len(node.args) == 1
    ):
        arg = _eval(node.args[0])
        if node.func.id == "factorial" and arg > 5000:
            raise ValueError("Faktorial terlalu besar")
        return FUNCS[node.func.id](arg)
    raise ValueError("Ekspresi tidak didukung")


def hitung(teks: str):
    teks = teks.replace("^", "**").replace("×", "*").replace("÷", "/").replace(",", ".")
    return _eval(ast.parse(teks, mode="eval"))


def tampil_biasa(x, desimal: int) -> str:
    """Angka biasa tanpa huruf E."""
    if isinstance(x, int):
        return str(x)
    s = f"{x:.{desimal}f}".rstrip("0").rstrip(".")
    return "0" if s in ("", "-0") else s


# ---------- UI ----------
st.set_page_config(page_title="Kalkulator", page_icon="🧮")
st.title("🧮 Kalkulator Tanpa E")
st.caption("Hasil selalu ditampilkan sebagai angka biasa, bukan notasi ilmiah.")

desimal = st.slider("Jumlah desimal maksimum", 0, 30, 10)
ekspresi = st.text_input("Ketik ekspresi", placeholder="contoh: 2^100 / 3 + sqrt(16)")

if "riwayat" not in st.session_state:
    st.session_state.riwayat = []

if ekspresi:
    try:
        hasil = hitung(ekspresi)
        biasa = tampil_biasa(hasil, desimal)
        st.success(f"= {biasa}")
        st.code(f"Notasi ilmiah: {hasil:.6e}" if not isinstance(hasil, int) else f"Notasi ilmiah: {float(hasil):.6e}")
        if not st.session_state.riwayat or st.session_state.riwayat[-1][0] != ekspresi:
            st.session_state.riwayat.append((ekspresi, biasa))
    except ZeroDivisionError:
        st.error("Tidak bisa dibagi nol.")
    except Exception as err:
        st.error(f"Error: {err}")

with st.expander("Fungsi yang didukung"):
    st.markdown(
        "- Operator: `+ - * / // % ^` dan kurung\n"
        "- Fungsi: `sqrt, sin, cos, tan` (derajat), `log` (basis 10), `ln, exp, abs, factorial`\n"
        "- Konstanta: `pi`, `e`"
    )

if st.session_state.riwayat:
    st.subheader("Riwayat")
    for ex, res in reversed(st.session_state.riwayat[-10:]):
        st.write(f"`{ex}` → **{res}**")
    if st.button("Hapus riwayat"):
        st.session_state.riwayat = []
        st.rerun()
