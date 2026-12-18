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
##  Tela da praia (1920x1080, fundo próprio)
## ============================================================
screen praia_screen():
    modal True
    fixed:
        style_prefix "custom"

        add "praia_bg" xysize (1920, 1080)

        ## Título
        frame:
            xpos 24 ypos 20
            background Solid("#120f1acc")
            padding (18, 8)
            text "Praia" size 34 color "#ffe1ef"

        ## Barra de opções na parte de baixo
        frame:
            xfill True
            yalign 1.0
            background Solid("#120f1ae6")
            padding (30, 20)

            hbox:
                xalign 0.5
                spacing 22

                button:
                    background Solid("#3a2333")
                    hover_background Solid("#54334a")
                    padding (24, 14)
                    action CallInNewContext("icecream_shift")
                    vbox:
                        spacing 4
                        text "Quiosque de Sorvete" size 26 color "#ffd166"
                        text "fazer sorvete para a Lia e atender clientes" size 16 color "#c8b6dd"
                        if icecream_visits > 0:
                            text "turnos feitos: [icecream_visits]" size 14 color "#9d8fb8"

                button:
                    background Solid("#3a2333")
                    hover_background Solid("#54334a")
                    padding (24, 14)
                    action CallInNewContext("claw_play")
                    vbox:
                        spacing 4
                        text "Máquina de Garra" size 26 color "#ff9ec4"
                        text "R$ [CLAW_COST] por partida" size 16 color "#c8b6dd"
                        text "brinquedos pegos: [toys_won]" size 14 color "#9d8fb8"

                button:
                    background Solid("#241c33")
                    hover_background Solid("#3a2f4d")
                    padding (24, 14)
                    yalign 0.5
                    action Hide("praia_screen")
                    text "Voltar ao quarto" size 22 color "#e8ddf5" yalign 0.5
