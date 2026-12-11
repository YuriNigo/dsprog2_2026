import flet as ft
import requests


AVAILABLE_ICONS = {
    "100", "101", "102", "104", "110", "112", "115",
    "200", "201", "202", "204", "210", "212", "215",
    "300", "301", "302", "303", "308", "311", "313", "314",
    "400", "401", "402", "403", "406", "411", "413", "414",
}

ICON_MAP = {
    "103": "102", "105": "104", "106": "102", "107": "102",
    "108": "102", "111": "110", "113": "112", "114": "112",
    "116": "115", "117": "115",
    "203": "202", "205": "204", "206": "202", "207": "202",
    "208": "202", "211": "210", "213": "212", "214": "212",
    "216": "215", "217": "215", "218": "212",
    "304": "303", "306": "300", "307": "300", "309": "303",
    "315": "314", "316": "314", "317": "314",
    "405": "400", "407": "406", "409": "403", "415": "414",
}


def icon_file(code):
    if code in AVAILABLE_ICONS:
        return f"{code}.svg"
    if code in ICON_MAP:
        return f"{ICON_MAP[code]}.svg"
    return f"{code[0]}00.svg"


def main(page: ft.Page):
    page.title = "天気アプリ"
    page.padding = 0

    header = ft.Container(
        content=ft.Text(
            "天気予報", size=20, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE
        ),
        bgcolor=ft.Colors.BLUE_700,
        padding=ft.Padding.symmetric(horizontal=16, vertical=12),
        width=float("inf"),
    )

    title_text = ft.Text("", size=24, weight=ft.FontWeight.BOLD)
    weather_text = ft.Text("", size=16)
    cards_row = ft.ResponsiveRow([], spacing=10, run_spacing=10)

    forecast_panel = ft.Container(
        content=ft.Column(
            [title_text, weather_text, cards_row],
            scroll=ft.ScrollMode.AUTO,
        ),
        padding=16,
        expand=True,
        bgcolor=ft.Colors.GREY_200,
    )

    def show_forecast(area_code):
        url = f"https://www.jma.go.jp/bosai/forecast/data/forecast/{area_code}.json"
        data = requests.get(url, timeout=10).json()

        area_forecast = data[0]["timeSeries"][0]["areas"][0]
        title_text.value = f"{area_forecast['area']['name']}の天気"
        weather_text.value = area_forecast["weathers"][0]

        weekly = data[1]["timeSeries"][0]
        dates = weekly["timeDefines"]
        weekly_area = weekly["areas"][0]
        temps = data[1]["timeSeries"][1]["areas"][0]

        cards = []
        for i in range(len(dates)):
            date = dates[i][:10]
            code = weekly_area["weatherCodes"][i]
            pop = weekly_area["pops"][i] or "-"
            temp_min = temps["tempsMin"][i] or "-"
            temp_max = temps["tempsMax"][i] or "-"

            cards.append(
                ft.Container(
                    content=ft.Column(
                        [
                            ft.Text(date, weight=ft.FontWeight.BOLD),
                            ft.Image(src=icon_file(code), width=60, height=60),
                            ft.Text(f"降水確率 {pop}%"),
                            ft.Text(f"{temp_min}℃ / {temp_max}℃"),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    bgcolor=ft.Colors.WHITE,
                    border_radius=10,
                    padding=12,
                    col={"sm": 6, "md": 4, "lg": 3},
                )
            )

        cards_row.controls = cards
        page.update()

    area_url = "https://www.jma.go.jp/bosai/common/const/area.json"
    area_data = requests.get(area_url, timeout=10).json()

    region_tiles = []
    for center_code, center in area_data["centers"].items():
        office_tiles = []
        for office_code in center["children"]:
            office = area_data["offices"][office_code]
            office_tiles.append(
                ft.ListTile(
                    title=ft.Text(office["name"]),
                    subtitle=ft.Text(office_code),
                    on_click=lambda e, code=office_code: show_forecast(code),
                )
            )

        region_tiles.append(
            ft.ExpansionTile(
                title=ft.Text(center["name"]),
                subtitle=ft.Text(center_code),
                controls=office_tiles,
            )
        )

    sidebar = ft.Container(
        content=ft.Column(
            [
                ft.Text("地域", size=14, weight=ft.FontWeight.BOLD, color=ft.Colors.GREY_700),
                *region_tiles,
            ],
            scroll=ft.ScrollMode.AUTO,
        ),
        width=220,
        bgcolor=ft.Colors.GREY_100,
        padding=12,
    )

    body = ft.Row(
        [sidebar, forecast_panel],
        expand=True,
        vertical_alignment=ft.CrossAxisAlignment.STRETCH,
    )

    page.add(ft.Column([header, body], expand=True, spacing=0))
    show_forecast("130000")


ft.run(main, assets_dir="src/assets")