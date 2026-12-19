## ============================================================
##  cozinha_system.rpy
##  A cozinha, separada do quarto: Crazy Cakes e volta ao quarto.
## ============================================================


init python:

    def ir_para_cozinha():
        open_place("cozinha_screen", tr_place)


## ============================================================
##  Tela da cozinha
## ============================================================
screen cozinha_screen():
    modal True
    fixed:
        at custom_zoom
        xysize (1280, 720)
        style_prefix "custom"

        add "images/bg_cozinha.png"
        add Solid("#0f0b1866")
        text "Cozinha" size 26 color "#ffe1b0" xpos 24 ypos 30

        button:
            xpos 340 ypos 180
            xysize (300, 160)
            background Solid("#3a3324")
            action CallInNewContext("crazy_cakes")
            vbox:
                align (0.5, 0.5)
                spacing 6
                text "Crazy Cakes" size 26 color "#e0b06a" xalign 0.5
                text "cozinhar bolos contra o tempo" size 15 color "#c9a26a" xalign 0.5

        button:
            xalign 0.5 yalign 1.0 offset (0, -30)
            xysize (280, 64)
            background Solid("#241c33")
            action Function(close_place, "cozinha_screen", tr_place)
            text "Voltar ao quarto" size 20 color "#e8ddf5" align (0.5, 0.5)
