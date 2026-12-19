## ============================================================
##  crazy_cakes.rpy
##  Minigame inspirado no Crazy Cakes de Hello Kitty: Happy
##  Party Pals (GBA): 6 bocas no fogão, 1 minuto, tigela de
##  massa, panquecas em estágios e prato para empilhar.
##
##  Como jogar:
##    - clique numa boca vazia para derramar a massa (crua)
##    - clique quando estiver "VIRAR!" para virar a panqueca
##    - clique quando estiver "PRONTA!" para levar ao prato
##    - se demorar, queima e vira carvão
##    - o tempo acaba em 60 segundos (1 minuto, como no original)
##
##  Como chamar:
##    - da história:   call crazy_cakes
##    - de uma tela:   action CallInNewContext("crazy_cakes")
## ============================================================


init python:

    import time

    CC_STOVES = 6
    CC_DURATION = 60.0

    ## Centros das 6 bocas na arte images/crazy_cakes/bg.png (1280x720)
    CC_BURNERS = [
        (501, 440), (639, 441), (776, 441),
        (485, 530), (639, 532), (793, 531),
    ]

    ## Centro e tamanho do prato na arte
    CC_PLATE = (1076, 529)
    CC_CAKE_SIZE = 104
    CC_PLATE_SIZE = 80

    ## Duração de cada estágio (segundos) e o próximo estágio.
    CC_PHASES = {
        "raw":   {"dur": 1.0,  "next": "side1", "sprite": "raw",   "label": "crua"},
        "side1": {"dur": 1.3,  "next": "flip",  "sprite": "side1", "label": "primeiro lado"},
        "flip":  {"dur": 2.2,  "next": "burnt", "sprite": "flip",  "label": "VIRAR!"},
        "side2": {"dur": 1.3,  "next": "ready", "sprite": "side2", "label": "segundo lado"},
        "ready": {"dur": 2.4,  "next": "burnt", "sprite": "ready", "label": "PRONTA!"},
        "burnt": {"dur": None, "next": None,    "sprite": "burnt", "label": "queimou"},
    }

    ## Tempo que a panqueca queimada fica na boca antes de sumir sozinha.
    CC_BURNT_CLEAR = 1.2

    def cc_start():
        store.cc_stoves = [None] * CC_STOVES
        store.cc_running = True
        store.cc_finished = False
        store.cc_golden = 0
        store.cc_burnt = 0
        store.cc_plate = 0
        store.cc_remaining = CC_DURATION
        store.cc_time_left = int(CC_DURATION)
        store.cc_end = time.time() + CC_DURATION
        renpy.restart_interaction()

    def cc_update():
        now = time.time()
        for i in range(CC_STOVES):
            p = store.cc_stoves[i]
            if p is None:
                continue
            info = CC_PHASES[p["phase"]]
            dur = info["dur"]
            if dur is None:
                ## Panqueca queimada: some sozinha depois de um tempo.
                if now - p["since"] >= CC_BURNT_CLEAR:
                    store.cc_stoves[i] = None
                continue
            if now - p["since"] >= dur:
                p["phase"] = info["next"]
                p["since"] = now
                if p["phase"] == "burnt":
                    store.cc_burnt += 1

    def cc_tick():
        if not store.cc_running:
            return
        now = time.time()
        remaining = store.cc_end - now
        if remaining <= 0:
            store.cc_remaining = 0.0
            store.cc_time_left = 0
            store.cc_running = False
            store.cc_finished = True
            renpy.restart_interaction()
            return

        store.cc_remaining = remaining
        store.cc_time_left = int(remaining + 0.999)

        cc_update()
        renpy.restart_interaction()

    def cc_click(i):
        if not store.cc_running:
            return
        now = time.time()
        cc_update()
        p = store.cc_stoves[i]
        if p is None:
            ## Boca vazia: derrama a massa.
            store.cc_stoves[i] = {"phase": "raw", "since": now}
        elif p["phase"] == "flip":
            ## Vira a panqueca para o segundo lado.
            p["phase"] = "side2"
            p["since"] = now
        elif p["phase"] == "ready":
            ## Leva a panqueca pronta para o prato.
            store.cc_golden += 1
            store.cc_plate += 1
            store.cc_stoves[i] = None
            renpy.notify("Bolo no prato! +1")
        elif p["phase"] == "burnt":
            ## Tira o carvão da boca.
            store.cc_stoves[i] = None
        renpy.restart_interaction()


## Pulso rápido dos avisos VIRAR!/PRONTA!
transform cc_pulse:
    alpha 0.65
    linear 0.22 alpha 1.0
    linear 0.22 alpha 0.65
    repeat


## ============================================================
##  Estado do minigame
## ============================================================
default cc_stoves = [None] * 6
default cc_running = False
default cc_finished = False
default cc_golden = 0
default cc_burnt = 0
default cc_plate = 0
default cc_remaining = 60.0
default cc_time_left = 60
default cc_end = 0.0


## ============================================================
##  Tela do Crazy Cakes
## ============================================================
screen crazy_cakes_screen():
    modal True
    fixed:
        at custom_zoom
        xysize (1280, 720)
        style_prefix "custom"

        add "images/crazy_cakes/bg.png"
        $ now = time.time()

        ## HUD compacto no canto superior esquerdo (não tampa o relógio)
        frame:
            xpos 14 ypos 12
            background Solid("#1a1428dd")
            padding (16, 8)
            hbox:
                spacing 22
                text "Crazy Cakes" size 20 color "#ffd166" yalign 0.5
                text "Tempo: [cc_time_left]s" size 19 color "#fff3c4" yalign 0.5
                text "Bolos: [cc_golden]" size 18 color "#5fd38d" yalign 0.5
                text "Queimados: [cc_burnt]" size 18 color "#e06a8a" yalign 0.5
                textbutton "Sair" action Return() yalign 0.5

        ## Panquecas empilhadas no prato
        if cc_plate > 0:
            for pi in range(min(cc_plate, 8)):
                add "images/crazy_cakes/ready.png":
                    xysize (CC_PLATE_SIZE, CC_PLATE_SIZE)
                    xpos CC_PLATE[0] - CC_PLATE_SIZE // 2 + ((pi % 3) - 1) * 4
                    ypos CC_PLATE[1] - CC_PLATE_SIZE // 2 - pi * 2

        ## 6 bocas do fogão (clicáveis)
        for i in range(CC_STOVES):
            $ bcx, bcy = CC_BURNERS[i]
            $ p = cc_stoves[i]
            button:
                xpos bcx - 64 ypos bcy - 42
                xysize (128, 84)
                background None
                hover_background Frame("hotspot_glow", 38, 38)
                action Function(cc_click, i)

                if p is None:
                    text "+" size 30 color "#ffffff77" outlines [(2, "#3a1a2a88", 0, 0)] align (0.5, 0.5)
                else:
                    $ info = CC_PHASES[p["phase"]]
                    $ el = now - p["since"]

                    add ("images/crazy_cakes/" + info["sprite"] + ".png"):
                        xysize (CC_CAKE_SIZE, CC_CAKE_SIZE)
                        align (0.5, 0.5)

                    ## Bolhinhas enquanto cozinha
                    if p["phase"] in ("side1", "flip", "side2", "ready"):
                        for k in range(4):
                            $ bt = (el * 1.7 + k * 0.29) % 1.0
                            add "images/crazy_cakes/bubble.png":
                                xysize (10 - k, 10 - k)
                                alpha (1.0 - bt * 0.7)
                                xpos 44 + ((k * 19) % 40)
                                ypos int(40 - bt * 28)

                    ## Aviso em cima da panqueca
                    if p["phase"] == "flip":
                        text "VIRAR!" size 16 color "#ffe14a" outlines [(2, "#3a1a00", 0, 0)] align (0.5, 0.02) at cc_pulse
                    elif p["phase"] == "ready":
                        text "PRONTA!" size 16 color "#7dffb0" outlines [(2, "#0a3a1a", 0, 0)] align (0.5, 0.02) at cc_pulse
                    elif p["phase"] == "burnt":
                        text "QUEIMOU" size 13 color "#ff9a9a" outlines [(2, "#2a0a0a", 0, 0)] align (0.5, 0.02)

                    ## Barra de tempo do estágio
                    if info["dur"] is not None:
                        $ left_frac = max(0.0, min(1.0, 1.0 - el / info["dur"]))
                        bar value StaticValue(left_frac, 1.0):
                            xysize (92, 5)
                            xalign 0.5
                            yalign 1.0
                            yoffset 2
                            left_bar Solid("#ffd24a")
                            right_bar Solid("#00000066")

        ## Resultado final
        if cc_finished:
            frame:
                align (0.5, 0.5)
                xsize 560
                background Solid("#241c33f2")
                padding (28, 24)
                vbox:
                    spacing 14
                    text "Tempo esgotado!" size 28 color "#ffd166" xalign 0.5
                    text "Bolos no prato: [cc_golden]" size 22 color "#5fd38d" xalign 0.5
                    text "Bolos queimados: [cc_burnt]" size 18 color "#e06a8a" xalign 0.5
                    hbox:
                        xalign 0.5
                        spacing 20
                        textbutton "Jogar de novo" action Function(cc_start)
                        textbutton "Voltar" action Return()

        timer 0.05 repeat True action Function(cc_tick)


label crazy_cakes:
    $ cc_start()
    call screen crazy_cakes_screen
    return
