## ============================================================
##  claw_machine.rpy
##  Máquina de garra de brinquedo, na praia.
##  Cada partida custa R$ 8. A garra se move sozinha; aperte
##  "Pegar" para descer. São 3 brinquedos e 3 chances de erro.
##  Os brinquedos pegos ficam guardados em toys_won.
##
##  Como chamar:
##    - da história:   call claw_play
##    - de uma tela:   action CallInNewContext("claw_play")
## ============================================================


init python:

    import time

    CLAW_COST = 8
    CLAW_MISS_LIMIT = 3
    CLAW_TOYS = ["toy_1", "toy_2", "toy_3"]
    CLAW_POS = {
        "toy_1": (600, 520),
        "toy_2": (860, 530),
        "toy_3": (1230, 510),
    }
    ## Faixa em que o centro da garra precisa estar para pegar cada brinquedo.
    CLAW_GRAB = {
        "toy_1": (660, 820),
        "toy_2": (900, 1060),
        "toy_3": (1287, 1447),
    }
    CLAW_CENTER_OFFSET = 129

    def claw_start_play():
        if store.money < CLAW_COST:
            renpy.notify("Moedas insuficientes. Você precisa de R$ %d." % CLAW_COST)
            return
        store.money -= CLAW_COST
        store.claw_x = 450
        store.claw_y = 20
        store.claw_dir = 1
        store.claw_dropping = False
        store.claw_active = True
        store.claw_finished = False
        store.claw_misses = 0
        store.claw_caught_play = []
        store.claw_last_msg = ""
        renpy.restart_interaction()

    def claw_try_grab():
        cx = store.claw_x + CLAW_CENTER_OFFSET
        grabbed = None
        for toy in CLAW_TOYS:
            lo, hi = CLAW_GRAB[toy]
            if lo <= cx <= hi and toy not in store.claw_caught_play:
                grabbed = toy
                break

        if grabbed:
            store.claw_caught_play.append(grabbed)
            store.toys_won += 1
            store.claw_last_msg = "Você pegou um brinquedo!"
            renpy.notify("Brinquedo pego!")
        else:
            store.claw_misses += 1
            store.claw_last_msg = "A garra escapou..."
            renpy.notify("A garra escapou! (%d/%d)" % (store.claw_misses, CLAW_MISS_LIMIT))

        if len(store.claw_caught_play) >= len(CLAW_TOYS) or store.claw_misses >= CLAW_MISS_LIMIT:
            store.claw_active = False
            store.claw_finished = True
            if store.claw_caught_play:
                store.computer_messages.append("Você ganhou %d brinquedo(s) na máquina de garra da praia." % len(store.claw_caught_play))

    def claw_tick():
        if not store.claw_active:
            return
        if store.claw_dropping:
            if store.claw_y < 240:
                store.claw_y += 24
            else:
                claw_try_grab()
                store.claw_dropping = False
        else:
            if store.claw_y > 20:
                store.claw_y -= 24
            else:
                store.claw_x += 14 * store.claw_dir
                if store.claw_x >= 1200 or store.claw_x <= 450:
                    store.claw_dir *= -1
                    store.claw_x = max(450, min(1200, store.claw_x))
        renpy.restart_interaction()


## ============================================================
##  Estado do minigame
## ============================================================
default claw_x = 450
default claw_y = 20
default claw_dir = 1
default claw_dropping = False
default claw_active = False
default claw_finished = False
default claw_misses = 0
default claw_caught_play = []
default claw_last_msg = ""
default toys_won = 0


## ============================================================
##  Tela da máquina de garra (1920x1080, arte do template)
## ============================================================
screen claw_machine_screen():
    modal True
    fixed:
        style_prefix "custom"
        add "bg_arcade"

        ## Brinquedos ainda na máquina
        for toy in CLAW_TOYS:
            if toy not in claw_caught_play:
                add toy xpos CLAW_POS[toy][0] ypos CLAW_POS[toy][1]

        add "claw_rail" xpos claw_x ypos 0
        add "claw" xpos claw_x ypos claw_y

        ## HUD
        frame:
            xalign 0.02 yalign 0.03
            background Solid("#120f1aee")
            padding (20, 12)
            hbox:
                spacing 26
                text "Máquina de Garra" size 30 color "#ffd166" yalign 0.5
                text "R$ [money]" size 26 color "#e8ddf5" yalign 0.5
                text "Brinquedos: [toys_won]" size 24 color "#5fd38d" yalign 0.5
                text "Erros: [claw_misses]/[CLAW_MISS_LIMIT]" size 24 color "#e06a8a" yalign 0.5

        if claw_last_msg and claw_active:
            frame:
                xalign 0.5 yalign 0.14
                background Solid("#120f1acc")
                padding (18, 8)
                text claw_last_msg size 24 color "#e8ddf5"

        ## Botão de pegar
        if claw_active and not claw_dropping and not claw_finished:
            frame:
                xalign 0.5 yalign 0.8
                background "#fff0f6ee"
                padding (38, 12)
                textbutton "PEGAR" action SetVariable("claw_dropping", True) text_size 40 text_idle_color "#c2185b" text_hover_color "#ff4081"

        frame:
            xalign 0.985 yalign 0.03
            background "#120f1acc"
            padding (16, 6)
            textbutton "Sair" action Return() text_size 22 text_idle_color "#e8ddf5" text_hover_color "#ffffff"

        ## Resultado
        if claw_finished:
            $ caught_count = len(claw_caught_play)
            frame:
                align (0.5, 0.5)
                xsize 640
                background Solid("#241c33")
                padding (34, 28)
                vbox:
                    spacing 18
                    text "Fim de jogo!" size 34 color "#ffd166" xalign 0.5
                    text "Brinquedos pegos nesta partida: [caught_count]" size 24 color "#5fd38d" xalign 0.5
                    text "Brinquedos no total: [toys_won]" size 22 color "#e8ddf5" xalign 0.5
                    if store.money >= CLAW_COST:
                        textbutton "Jogar de novo (R$ [CLAW_COST])" action Function(claw_start_play) xalign 0.5 text_size 24
                    else:
                        text "Moedas insuficientes para jogar de novo." size 20 color "#e06a8a" xalign 0.5
                    textbutton "Voltar" action Return() xalign 0.5 text_size 24

        timer 0.03 repeat True action Function(claw_tick)


label claw_play:
    $ claw_start_play()
    if claw_active:
        call screen claw_machine_screen
    return
