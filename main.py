from dataclasses import field
import math

import flet as ft


@ft.control
class CalcButton(ft.Button):
    expand: int = field(default_factory=lambda: 1)


@ft.control
class DigitButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.WHITE_24
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.ORANGE
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ExtraActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.BLUE_GREY_100
    color: ft.Colors = ft.Colors.BLACK


@ft.control
class SciButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.BLUE_GREY_700
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class CalcApp(ft.Container):
    def __init__(self):
        super().__init__()
        self.reset()
        self.width = 380
        self.bgcolor = ft.Colors.BLACK
        self.border_radius = ft.BorderRadius.all(20)
        self.padding = 20
        self.result = ft.Text(value="0", size=28, color=ft.Colors.WHITE)

        self.content = ft.Column(
            controls=[
                ft.Row(controls=[self.result], alignment=ft.MainAxisAlignment.END),
                ft.Row(
                    controls=[
                        SciButton(content="sin", on_click=self.button_clicked),
                        SciButton(content="cos", on_click=self.button_clicked),
                        SciButton(content="tan", on_click=self.button_clicked),
                        SciButton(content="sqrt", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        SciButton(content="log", on_click=self.button_clicked),
                        SciButton(content="x²", on_click=self.button_clicked),
                        ExtraActionButton(content="AC", on_click=self.button_clicked),
                        ExtraActionButton(content="+/-", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        ExtraActionButton(content="%", on_click=self.button_clicked),
                        ActionButton(content="/", on_click=self.button_clicked),
                        ActionButton(content="*", on_click=self.button_clicked),
                        ActionButton(content="-", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="7", on_click=self.button_clicked),
                        DigitButton(content="8", on_click=self.button_clicked),
                        DigitButton(content="9", on_click=self.button_clicked),
                        ActionButton(content="+", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="4", on_click=self.button_clicked),
                        DigitButton(content="5", on_click=self.button_clicked),
                        DigitButton(content="6", on_click=self.button_clicked),
                        ActionButton(content="=", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="1", on_click=self.button_clicked),
                        DigitButton(content="2", on_click=self.button_clicked),
                        DigitButton(content="3", on_click=self.button_clicked),
                        DigitButton(content=".", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="0", expand=1, on_click=self.button_clicked),
                    ]
                ),
            ]
        )

    def reset(self):
        self.operand1 = 0.0
        self.operator = ""
        self.new_operand = True

    def format_number(self, num: float) -> str:
        if math.isnan(num) or math.isinf(num):
            return "Error"
        rounded = round(num, 10)
        if rounded.is_integer():
            return str(int(rounded))
        return str(rounded)

    def calculate(self, a: float, b: float, op: str) -> float:
        if op == "+":
            return a + b
        if op == "-":
            return a - b
        if op == "*":
            return a * b
        if op == "/":
            if b == 0:
                return float("nan")
            return a / b
        return b

    def apply_scientific(self, func_name: str, value: float) -> float:
        if func_name == "sin":
            return math.sin(math.radians(value))
        if func_name == "cos":
            return math.cos(math.radians(value))
        if func_name == "tan":
            if math.cos(math.radians(value)) == 0:
                return float("nan")
            return math.tan(math.radians(value))
        if func_name == "sqrt":
            if value < 0:
                return float("nan")
            return math.sqrt(value)
        if func_name == "log":
            if value <= 0:
                return float("nan")
            return math.log10(value)
        if func_name == "x²":
            return value ** 2
        return value

    def button_clicked(self, e: ft.ControlEvent):
        data = e.control.content
        current_text = self.result.value or "0"

        if data == "AC":
            self.reset()
            self.result.value = "0"

        elif data in ("0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "."):
            if current_text == "Error" or self.new_operand:
                self.result.value = "0." if data == "." else data
                self.new_operand = False
            else:
                if data == "." and "." in current_text:
                    return
                self.result.value = current_text + data

        elif data == "+/-":
            if current_text not in ("0", "Error"):
                if current_text.startswith("-"):
                    self.result.value = current_text[1:]
                else:
                    self.result.value = "-" + current_text

        elif data == "%":
            if current_text != "Error":
                val = float(current_text) / 100.0
                self.result.value = self.format_number(val)
                self.new_operand = True

        elif data in ("sin", "cos", "tan", "sqrt", "log", "x²"):
            if current_text != "Error":
                val = float(current_text)
                res = self.apply_scientific(data, val)
                self.result.value = self.format_number(res)
                self.new_operand = True

        elif data in ("+", "-", "*", "/"):
            if current_text != "Error":
                val = float(current_text)
                if self.operator and not self.new_operand:
                    self.operand1 = self.calculate(self.operand1, val, self.operator)
                    self.result.value = self.format_number(self.operand1)
                else:
                    self.operand1 = val
                self.operator = data
                self.new_operand = True

        elif data == "=":
            if current_text != "Error" and self.operator:
                val = float(current_text)
                res = self.calculate(self.operand1, val, self.operator)
                self.result.value = self.format_number(res)
                self.operand1 = 0.0
                self.operator = ""
                self.new_operand = True

        self.result.update()


def main(page: ft.Page):
    page.title = "科学電卓"
    calc = CalcApp()
    page.add(calc)


if __name__ == "__main__":
    ft.run(main)