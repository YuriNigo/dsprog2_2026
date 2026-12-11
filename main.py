import flet as ft
import requests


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
    weather_text = ft.Text("", size=18)

    forecast_panel = ft.Container(
        content=ft.Column([title_text, weather_text]),
        padding=16,
        expand=True,
    )

    def show_forecast(area_code):
        url = f"https://www.jma.go.jp/bosai/forecast/data/forecast/{area_code}.json"
        data = requests.get(url, timeout=10).json()

        area_forecast = data[0]["timeSeries"][0]["areas"][0]
        title_text.value = f"{area_forecast['area']['name']}の天気"
        weather_text.value = area_forecast["weathers"][0]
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