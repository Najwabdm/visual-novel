## ============================================================
##  crazy_cakes.rpy
##  Minigame de cozinha estilo Cooking Mama.
##  6 fogões, 100 segundos, panquecas em estágios:
##  crua -> primeiro lado -> VIRAR -> segundo lado -> PRONTA
##  (ou queimada se deixar passar do ponto).
##
##  Começa devagar e acelera com o tempo: a cada 20 segundos o
##  ritmo sobe e as janelas de tempo ficam mais curtas.
##
##  Como chamar:
##    - da história:   call crazy_cakes
##    - de uma tela:   action CallInNewContext("crazy_cakes")
## ============================================================


init python:

    import time

    CC_STOVES = 6
    CC_DURATION = 100.0
    CC_LEVEL_TIME = 20.0
    CC_MAX_LEVEL = 4

    ## Nomes do ritmo mostrados no HUD, por nível.
    CC_LEVEL_NAMES = ["Calmo", "Aquecendo", "Agitado", "Correria", "Caos"]

    ## Duração base de cada estágio (segundos) e o próximo estágio.
    CC_PHASES = {
        "raw":   {"dur": 3.0,  "next": "side1", "color": "#efe3b8", "label": "crua"},
        "side1": {"dur": 2.6,  "next": "flip",  "color": "#d9b36a", "label": "primeiro lado"},
        "flip":  {"dur": 5.0,  "next": "burnt", "color": "#f2c45e", "label": "VIRAR!"},
        "side2": {"dur": 2.6,  "next": "ready", "color": "#e3ad4c", "label": "segundo lado"},
        "ready": {"dur": 4.0,  "next": "burnt", "color": "#ffd24a", "label": "PRONTA!"},
        "burnt": {"dur": None, "next": None,    "color": "#2b2320", "label": "queimou"},
    }

    ## Fator de velocidade por nível: 1.0 no começo, 0.6 no caos.
    def cc_factor(level):
        level = max(0, min(CC_MAX_LEVEL, level))
        return 1.0 - 0.10 * level

    def cc_dur(phase):
        base = CC_PHASES[phase]["dur"]
        if base is None:
            return None
        return base * cc_factor(store.cc_level)

    def cc_start():
        store.cc_stoves = [None] * CC_STOVES
        store.cc_running = True
        store.cc_finished = False
        store.cc_golden = 0
        store.cc_burnt = 0
        store.cc_combo = 0
        store.cc_best_combo = 0
        store.cc_level = 0
        store.cc_max_level = 0
        store.cc_remaining = CC_DURATION
        store.cc_time_left = int(CC_DURATION)
        store.cc_end = time.time() + CC_DURATION
        renpy.restart_interaction()

    def cc_update():
        now = time.time()
        for p in store.cc_stoves:
            if p is None:
                continue
            info = CC_PHASES[p["phase"]]
            dur = cc_dur(p["phase"])
            if dur is not None and now - p["since"] >= dur:
                p["phase"] = info["next"]
                p["since"] = now
                if p["phase"] == "burnt":
                    store.cc_burnt += 1
                    store.cc_combo = 0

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

        ## Sobe o ritmo conforme o tempo passa.
        elapsed = CC_DURATION - remaining
        level = min(CC_MAX_LEVEL, int(elapsed // CC_LEVEL_TIME))
        if level > store.cc_level:
            store.cc_level = level
            store.cc_max_level = max(store.cc_max_level, level)
            renpy.notify("Ritmo %d: %s!" % (level + 1, CC_LEVEL_NAMES[level]))

        cc_update()
        renpy.restart_interaction()

    def cc_click(i):
        if not store.cc_running:
            return
        now = time.time()
        cc_update()
        p = store.cc_stoves[i]
        if p is None:
            store.cc_stoves[i] = {"phase": "raw", "since": now}
        elif p["phase"] == "flip":
            p["phase"] = "side2"
            p["since"] = now
        elif p["phase"] == "ready":
            store.cc_golden += 1
            store.cc_combo += 1
            store.cc_best_combo = max(store.cc_best_combo, store.cc_combo)
            store.cc_stoves[i] = None
            if store.cc_combo > 0 and store.cc_combo % 5 == 0:
                store.cc_golden += 1
                renpy.notify("Combo x%d! Panqueca perfeita +1 bônus" % store.cc_combo)
            else:
                renpy.notify("Panqueca perfeita! +1")
        elif p["phase"] == "burnt":
            store.cc_stoves[i] = None
            store.cc_combo = 0
        renpy.restart_interaction()


## ============================================================
##  Estado do minigame
## ============================================================
default cc_stoves = [None] * 6
default cc_running = False
default cc_finished = False
default cc_golden = 0
default cc_burnt = 0
default cc_combo = 0
default cc_best_combo = 0
default cc_level = 0
default cc_max_level = 0
default cc_remaining = 100.0
default cc_time_left = 100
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

        add "images/bg_cozinha.png"
        add Solid("#0f0b18aa")
        $ now = time.time()

        ## HUD
        frame:
            xfill True
            yalign 0.0
            background Solid("#120f1a")
            padding (16, 10)
            hbox:
                spacing 24
                text "Crazy Cakes" size 22 color "#ffd166" yalign 0.5
                text "Tempo: [cc_time_left]s" size 20 color "#e8ddf5" yalign 0.5
                text "Perfeitas: [cc_golden]" size 18 color "#5fd38d" yalign 0.5
                text "Queimadas: [cc_burnt]" size 18 color "#e06a8a" yalign 0.5
                text "Ritmo [cc_level + 1]: [CC_LEVEL_NAMES[cc_level]]" size 18 color "#ffb86b" yalign 0.5
                if cc_combo >= 2:
                    text "Combo x[cc_combo]" size 18 color "#ffd166" yalign 0.5
                textbutton "Sair" action Return() xalign 1.0

        ## 6 fogões em grade 3x2
        grid 3 2:
            align (0.5, 0.55)
            spacing 22

            for i in range(CC_STOVES):
                button:
                    xysize (300, 230)
                    background Solid("#241c33")
                    action Function(cc_click, i)

                    $ p = cc_stoves[i]

                    if p is None:
                        vbox:
                            align (0.5, 0.5)
                            spacing 6
                            text ("Fogão " + str(i + 1)) size 15 color "#6f6388" xalign 0.5
                            text "+ massa" size 22 color "#9d8fb8" xalign 0.5
                    else:
                        $ info = CC_PHASES[p["phase"]]
                        $ el = now - p["since"]
                        $ dur = cc_dur(p["phase"])

                        vbox:
                            align (0.5, 0.5)
                            spacing 10

                            fixed:
                                xysize (170, 120)
                                align (0.5, 0.5)

                                add Solid(info["color"]) xpos 10 ypos 10 xysize (150, 100)

                                ## Bolhas enquanto cozinha (mais rápidas conforme o ritmo)
                                if p["phase"] in ("side1", "flip", "side2", "ready"):
                                    for k in range(6):
                                        $ bt = (el * (1.8 + cc_level * 0.5) + k * 0.29) % 1.0
                                        $ bx = 18 + ((k * 29) % 124)
                                        $ by = int(96 - bt * 78)
                                        add Solid("#ffffff99") xpos bx ypos by xysize (7, 7)

                            text info["label"] size 18 color ("#3a2a10" if p["phase"] == "ready" else "#e8ddf5") xalign 0.5

                            if dur is not None:
                                $ left_frac = max(0.0, min(1.0, 1.0 - el / dur))
                                bar value StaticValue(left_frac, 1.0) xsize 150 ysize 8 xalign 0.5 left_bar Solid("#ffd24a") right_bar Solid("#2a2435")

        ## Resultado final
        if cc_finished:
            frame:
                align (0.5, 0.5)
                xsize 560
                background Solid("#241c33")
                padding (28, 24)
                vbox:
                    spacing 16
                    text "Tempo esgotado!" size 28 color "#ffd166" xalign 0.5
                    text "Panquecas douradas perfeitas: [cc_golden]" size 20 color "#5fd38d" xalign 0.5
                    text "Panquecas queimadas: [cc_burnt]" size 18 color "#e06a8a" xalign 0.5
                    text "Melhor combo: x[cc_best_combo]" size 18 color "#ffd166" xalign 0.5
                    text "Ritmo máximo: [cc_max_level + 1] ([CC_LEVEL_NAMES[cc_max_level]])" size 18 color "#ffb86b" xalign 0.5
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
