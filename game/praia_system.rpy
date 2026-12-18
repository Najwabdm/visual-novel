## ============================================================
##  praia_system.rpy
##  A praia, fora do apartamento: quiosque de sorvete e
##  máquina de garra de brinquedo.
## ============================================================


init python:

    def ir_para_praia():
        if advance_time(30, 5, run_event=False):
            renpy.show_screen("praia_screen")
            renpy.restart_interaction()


## ============================================================
##  Tela da praia (1280x720, ampliada para 1920x1080)
## ============================================================
screen praia_screen():
    modal True
    fixed:
        at custom_zoom
        xysize (1280, 720)
        style_prefix "custom"

        ## Fundo provisório: céu, mar e areia
        add Solid("#8ec9e8")
        add Solid("#bfe6ff") xysize (140, 70) xpos 120 ypos 70
        add Solid("#3d7ea6") xysize (1280, 160) ypos 300
        add Solid("#e6cfa0") xysize (1280, 260) ypos 460

        text "Praia" size 34 color "#16324a" xpos 30 ypos 22
        text "Quiosque de sorvete e máquina de garra no calçadão." size 16 color "#16324a" xpos 32 ypos 68

        ## Quiosque de sorvete
        button:
            xpos 80 ypos 280
            xysize (350, 220)
            background Solid("#f4e3c3")
            action CallInNewContext("icecream_shift")
            vbox:
                align (0.5, 0.5)
                spacing 8
                text "Quiosque de Sorvete" size 24 color "#5a3a1a" xalign 0.5
                text "fazer sorvete para a Lia" size 15 color "#7a5a3a" xalign 0.5
                text "e atender clientes" size 15 color "#7a5a3a" xalign 0.5
                if icecream_visits > 0:
                    text "turnos feitos: [icecream_visits]" size 13 color "#9a7a5a" xalign 0.5

        ## Máquina de garra
        button:
            xpos 500 ypos 280
            xysize (350, 220)
            background Solid("#e8c9d8")
            action CallInNewContext("claw_play")
            vbox:
                align (0.5, 0.5)
                spacing 8
                text "Máquina de Garra" size 24 color "#5a2a44" xalign 0.5
                text "R$ [CLAW_COST] por partida" size 15 color "#7a4a64" xalign 0.5
                text "brinquedos pegos: [toys_won]" size 15 color "#7a4a64" xalign 0.5

        ## Voltar
        textbutton "Voltar ao quarto" action Hide("praia_screen") xalign 0.5 yalign 0.94 text_size 22
