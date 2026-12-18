## ============================================================
##  custom_gui.rpy
##  Ajustes dos painéis próprios (Hub, guarda-roupa, cartas,
##  minigames) para conviverem com o pacote black_pink_gui.
##
##  O pacote trabalha em 1920x1080. Nossos painéis foram feitos
##  em 1280x720, então eles são ampliados em 1,5x.
## ============================================================

## Amplia um painel de 1280x720 para 1920x1080.
transform custom_zoom:
    zoom 1.5


## Estilos próprios dos painéis: mantêm a fonte original (DejaVu)
## e cores claras, para não depender do visual do pacote.
style custom_text is default:
    font "DejaVuSans.ttf"
    color "#e8ddf5"

style custom_button is default

style custom_button_text is button_text:
    font "DejaVuSans.ttf"
    size 20
    idle_color "#e8ddf5"
    hover_color "#ffffff"
    selected_color "#ffd166"
    insensitive_color "#6f6388"

style custom_frame is default

style custom_input is input:
    font "DejaVuSans.ttf"

## O jogo não usa diálogo, então tira os 3 botões flutuantes
## (voltar, pular e auto) e o menu lateral que vinham com o pacote.
init 999 python:
    if "quick_menu" in config.overlay_screens:
        config.overlay_screens.remove("quick_menu")
