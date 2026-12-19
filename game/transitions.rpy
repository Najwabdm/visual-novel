## ============================================================
##  transitions.rpy
##  Transições de animação do pacote MVN Transitions.
##  As telas do jogo ficam na camada "screens", então a transição
##  é aplicada nessa camada (renpy.transition(..., layer="screens")).
## ============================================================

define tr_place = MVNRipple01        # trocar de lugar (quarto, cozinha, rua, praia)
define tr_room = MVNBasic01          # mudar o período do dia (relógio / dormir)
define tr_minigame = MVNSwirl01      # abrir e fechar janelas e minigames


init python:

    def screen_transition(trans):
        renpy.transition(trans, layer="screens")

    def open_place(screen_name, trans=None):
        screen_transition(trans or tr_place)
        renpy.show_screen(screen_name)
        renpy.restart_interaction()

    def close_place(screen_name, trans=None):
        screen_transition(trans or tr_place)
        renpy.hide_screen(screen_name)
        renpy.restart_interaction()
