## ============================================================
##  love_laser.rpy
##  Minigame arcade: a garota dispara um laser rosa pelos olhos
##  para conquistar meninos no corredor da escola antes que o
##  sinal toque. Tem rivais, disputa, meninos especiais, energia
##  e Super Laser.
##
##  Controles:
##    - mouse: a garota segue o X do mouse (mire embaixo do menino)
##    - segurar clique esquerdo: laser contínuo (ou clicar rápido)
##    - ESPAÇO: ativa o Super Laser quando estiver pronto
##
##  Como chamar:
##    - da história:   call love_laser
##    - de uma tela:   action CallInNewContext("love_laser")
## ============================================================


init python:

    import time

    LL_DURATION = 75.0
    LL_PLAYER_FEET = 668
    LL_BOY_ZOOM = 0.66
    LL_RIVAL_ZOOM = 0.70
    LL_FOLLOWER_ZOOM = 0.42
    LL_LANES = [388, 496, 604]
    LL_MIN_X = 90.0
    LL_MAX_X = 1140.0
    LL_SUPER_TIME = 5.0
    LL_SPRITES = ["boy1", "boy2", "boy3"]

    def ll_start():
        store.ll_player_x = 640.0
        store.ll_firing = False
        store.ll_target = None
        store.ll_boys = []
        store.ll_rivals = [
            {"id": 0, "x": 300.0, "y": 656, "dir": 1, "speed": 95.0, "target": None, "followers": []},
            {"id": 1, "x": 900.0, "y": 656, "dir": -1, "speed": 80.0, "target": None, "followers": []},
        ]
        store.ll_followers = []
        store.ll_running = True
        store.ll_finished = False
        store.ll_score = 0
        store.ll_conquered = 0
        store.ll_special = 0
        store.ll_energy = 100.0
        store.ll_next_id = 1
        store.ll_super_ready = False
        store.ll_super_until = 0.0
        now = time.time()
        store.ll_last = now
        store.ll_end = now + LL_DURATION
        store.ll_remaining = LL_DURATION
        store.ll_time_left = int(LL_DURATION)
        store.ll_next_spawn = now
        renpy.restart_interaction()

    def ll_boy_by_id(bid):
        for b in store.ll_boys:
            if b["id"] == bid and b["conquered"] is None:
                return b
        return None

    def ll_spawn(now):
        lane = renpy.random.choice(LL_LANES)
        from_left = renpy.random.random() < 0.5
        special = renpy.random.random() < 0.15
        speed = renpy.random.uniform(55.0, 100.0) * (0.85 if special else 1.0)
        store.ll_boys.append({
            "id": store.ll_next_id,
            "x": -85.0 if from_left else 1350.0,
            "lane": lane,
            "dir": 1 if from_left else -1,
            "speed": speed,
            "special": special,
            "progress": 0.0,
            "rprogress": 0.0,
            "rival": None,
            "conquered": None,
            "sprite": renpy.random.choice(LL_SPRITES),
        })
        store.ll_next_id += 1

    def ll_tick():
        if not store.ll_running:
            return

        now = time.time()
        dt = min(0.12, max(0.0, now - store.ll_last))
        store.ll_last = now

        remaining = store.ll_end - now
        if remaining <= 0:
            store.ll_remaining = 0.0
            store.ll_time_left = 0
            store.ll_running = False
            store.ll_finished = True
            store.ll_firing = False
            store.ll_target = None
            renpy.restart_interaction()
            return
        store.ll_remaining = remaining
        store.ll_time_left = int(remaining + 0.999)

        ## A garota segue o X do mouse.
        mx, my = renpy.get_mouse_pos()
        goal = max(LL_MIN_X, min(LL_MAX_X, float(mx)))
        store.ll_player_x += (goal - store.ll_player_x) * min(1.0, dt * 12.0)

        ## Spawn de meninos.
        live = [b for b in store.ll_boys if b["conquered"] is None]
        if now >= store.ll_next_spawn and len(live) < 7:
            ll_spawn(now)
            store.ll_next_spawn = now + renpy.random.uniform(1.0, 2.2)

        ## Mover meninos e remover quem saiu da tela.
        kept = []
        for b in store.ll_boys:
            if b["conquered"] is None:
                b["x"] += b["dir"] * b["speed"] * dt
                if b["x"] < -100.0 or b["x"] > 1370.0:
                    continue
            kept.append(b)
        store.ll_boys = kept

        ## Alvo do jogador: menino mais perto do X da garota.
        best = None
        best_d = 110.0
        for b in store.ll_boys:
            if b["conquered"] is not None:
                continue
            d = abs((b["x"] + 25.0) - store.ll_player_x)
            if d < best_d:
                best_d = d
                best = b
        store.ll_target = best["id"] if best else None

        ## Laser do jogador.
        super_on = now < store.ll_super_until
        if store.ll_firing and store.ll_energy > 0.0 and best is not None:
            store.ll_energy = max(0.0, store.ll_energy - 16.0 * dt)
            rate = 24.0
            if store.ll_energy < 15.0:
                rate *= 0.45
            if super_on:
                rate *= 3.0
            if best["special"]:
                rate *= 0.5
            best["progress"] = min(100.0, best["progress"] + rate * dt)
        else:
            store.ll_energy = min(100.0, store.ll_energy + 12.0 * dt)

        ## Rivais.
        for rv in store.ll_rivals:
            tgt = None
            if rv["target"] is not None:
                tgt = ll_boy_by_id(rv["target"])
                if tgt is None:
                    rv["target"] = None
            if tgt is None:
                cands = [
                    b for b in store.ll_boys
                    if b["conquered"] is None and b["rival"] is None and abs((b["x"] + 25.0) - rv["x"]) < 300.0
                ]
                if cands:
                    tgt = min(cands, key=lambda b: abs((b["x"] + 25.0) - rv["x"]))
                    tgt["rival"] = rv["id"]
                    rv["target"] = tgt["id"]

            desired = (tgt["x"] if tgt else rv["x"] + rv["dir"] * 200.0)
            if desired > rv["x"] + 4.0:
                rv["x"] += rv["speed"] * dt
            elif desired < rv["x"] - 4.0:
                rv["x"] -= rv["speed"] * dt
            rv["x"] = max(LL_MIN_X - 20.0, min(LL_MAX_X + 20.0, rv["x"]))

            if tgt is not None and abs((tgt["x"] + 25.0) - rv["x"]) < 70.0:
                tgt["rprogress"] = min(100.0, tgt["rprogress"] + 9.0 * dt)

        ## Quem conquistou cada menino.
        for b in store.ll_boys:
            if b["conquered"] is not None:
                continue
            owner = None
            if b["progress"] >= 100.0:
                owner = "player"
            elif b["rprogress"] >= 100.0:
                owner = "rival"
            if owner is None:
                continue

            b["conquered"] = owner
            rival_id = b["rival"]
            b["rival"] = None

            if owner == "player":
                pts = 3 if b["special"] else 1
                store.ll_score += pts
                store.ll_conquered += 1
                if b["special"]:
                    store.ll_special += 1
                store.ll_followers.append({"special": b["special"], "sprite": b["sprite"]})
                if store.ll_conquered % 5 == 0:
                    store.ll_super_ready = True
                if rival_id is not None:
                    for rv in store.ll_rivals:
                        if rv["id"] == rival_id:
                            rv["target"] = None
            else:
                if rival_id is not None:
                    for rv in store.ll_rivals:
                        if rv["id"] == rival_id:
                            rv["target"] = None
                            rv["followers"].append({"special": b["special"], "sprite": b["sprite"]})

        store.ll_boys = [b for b in store.ll_boys if b["conquered"] is None]

        renpy.restart_interaction()

    def ll_mouse_down():
        if not store.ll_running:
            return
        store.ll_firing = True
        now = time.time()
        b = ll_boy_by_id(store.ll_target) if store.ll_target is not None else None
        if b is not None and store.ll_energy > 0.0:
            rate = 7.0
            if now < store.ll_super_until:
                rate *= 2.0
            if b["special"]:
                rate *= 0.5
            b["progress"] = min(100.0, b["progress"] + rate)
            store.ll_energy = max(0.0, store.ll_energy - 3.0)
        renpy.restart_interaction()

    def ll_mouse_up():
        store.ll_firing = False
        renpy.restart_interaction()

    def ll_activate_super():
        if not store.ll_running or not store.ll_super_ready:
            return
        now = time.time()
        if now >= store.ll_super_until:
            store.ll_super_until = now + LL_SUPER_TIME
            store.ll_super_ready = False
            renpy.restart_interaction()


## ============================================================
##  Estado do minigame
## ============================================================
default ll_player_x = 640.0
default ll_firing = False
default ll_target = None
default ll_boys = []
default ll_rivals = []
default ll_followers = []
default ll_running = False
default ll_finished = False
default ll_score = 0
default ll_conquered = 0
default ll_special = 0
default ll_energy = 100.0
default ll_next_id = 1
default ll_super_ready = False
default ll_super_until = 0.0
default ll_last = 0.0
default ll_end = 0.0
default ll_remaining = 75.0
default ll_time_left = 75
default ll_next_spawn = 0.0


## ============================================================
##  Tela do Love Laser
## ============================================================
transform ll_bob:
    yoffset 0
    linear 0.6 yoffset -4
    linear 0.6 yoffset 0
    repeat

screen love_laser_screen():
    modal True
    fixed:
        at custom_zoom
        xysize (1280, 720)
        style_prefix "custom"

        add "images/bg_corredor_laser.png"
        add Solid("#1a162655")

        $ now = time.time()
        $ super_on = now < ll_super_until
        $ tb = ll_boy_by_id(ll_target) if ll_target is not None else None
        $ laser_on = ll_running and ll_firing and tb is not None and ll_energy > 0.0

        key "mousedown_1" action Function(ll_mouse_down)
        key "mouseup_1" action Function(ll_mouse_up)
        key "K_SPACE" action Function(ll_activate_super)

        ## HUD
        frame:
            xfill True
            yalign 0.0
            background Solid("#120f1a")
            padding (16, 10)
            hbox:
                spacing 26
                text "Love Laser" size 22 color "#ff7ab8" yalign 0.5
                text "Sinal em: [ll_time_left]s" size 20 color "#e8ddf5" yalign 0.5
                text "Pontos: [ll_score]" size 20 color "#ffd166" yalign 0.5
                text "Conquistadas: [ll_conquered]" size 16 color "#cbbddb" yalign 0.5
                hbox:
                    spacing 6
                    yalign 0.5
                    text "Energia" size 14 color "#9d8fb8" yalign 0.5
                    bar value StaticValue(ll_energy, 100.0) xsize 140 ysize 14 yalign 0.5 left_bar Solid("#ff4fa3") right_bar Solid("#2a2435")
                if super_on:
                    text "SUPER LASER!" size 18 color "#ffe14a" yalign 0.5
                elif ll_super_ready:
                    textbutton "Ativar Super Laser (Espaço)" action Function(ll_activate_super)
                textbutton "Desistir" action Return() xalign 1.0 background Solid("#3a2a5aee") hover_background Solid("#5a3f8aee") padding (12, 4) text_size 14 text_color "#e8ddf5" text_hover_color "#ffffff"


        ## Meninos
        for b in ll_boys:
            if b["conquered"] is None:
                $ bx = int(b["x"])
                $ by = int(b["lane"])
                $ boy_h = int(240 * LL_BOY_ZOOM)

                add ("images/love_laser/" + b.get("sprite", "boy1") + ".png") at ll_bob xpos bx + 25 xanchor 0.5 ypos by yanchor 1.0 zoom LL_BOY_ZOOM

                if b["special"]:
                    text "★" size 24 color "#ffe14a" outlines [(2, "#1a1420", 0, 0)] xpos bx + 48 ypos by - boy_h + 4

                ## Barra do jogador (rosa)
                if b["progress"] > 0.0:
                    frame:
                        xpos bx + 25 - 36
                        ypos by - boy_h - 22
                        xysize (72, 9)
                        background Solid("#2a2435")
                        add Solid("#ff4fa3") xysize (max(1, int(72 * b["progress"] / 100.0)), 9)

                ## Barra da rival (amarela)
                if b["rprogress"] > 0.0:
                    frame:
                        xpos bx + 25 - 36
                        ypos by - boy_h - 11
                        xysize (72, 9)
                        background Solid("#2a2435")
                        add Solid("#e8c84a") xysize (max(1, int(72 * b["rprogress"] / 100.0)), 9)

                ## Aviso de disputa
                if b["progress"] > 0.0 and b["rprogress"] > 0.0:
                    text "DISPUTA!" size 13 color "#ffe14a" outlines [(2, "#3a2400", 0, 0)] xpos bx - 4 ypos by - boy_h - 44

        ## Laser rosa (bolinhas entre os olhos da garota e o alvo)
        if laser_on and tb is not None:
            $ lx0 = ll_player_x + 25.0
            $ ly0 = LL_PLAYER_FEET - 138.0
            $ lx1 = tb["x"] + 25.0
            $ ly1 = tb["lane"] - int(240 * LL_BOY_ZOOM * 0.5)
            for k in range(18):
                $ t = k / 17.0
                $ px = int(lx0 + (lx1 - lx0) * t)
                $ py = int(ly0 + (ly1 - ly0) * t)
                add Solid("#ffe14a" if super_on else "#ff4fa3") xpos px - 4 ypos py - 4 xysize (10 if super_on else 8, 10 if super_on else 8)

        ## Rivais
        for rv in ll_rivals:
            $ rx = int(rv["x"])
            for fi, f in enumerate(rv["followers"]):
                $ fspr = (f.get("sprite", "boy1") if isinstance(f, dict) else "boy1")
                add ("images/love_laser/" + fspr + ".png") xpos max(10, rx - (fi + 1) * 66) + 20 xanchor 0.5 ypos rv["y"] - 6 yanchor 1.0 zoom LL_FOLLOWER_ZOOM
            add ("images/love_laser/" + ("rival1" if rv["id"] == 0 else "rival2") + ".png") at ll_bob xpos rx + 24 xanchor 0.5 ypos rv["y"] yanchor 1.0 zoom LL_RIVAL_ZOOM

        ## Filas de seguidores do jogador
        for fi, f in enumerate(ll_followers):
            $ fspr = (f.get("sprite", "boy1") if isinstance(f, dict) else "boy1")
            add ("images/love_laser/" + fspr + ".png") xpos max(10, int(ll_player_x) - (fi + 1) * 72) + 20 xanchor 0.5 ypos LL_PLAYER_FEET yanchor 1.0 zoom LL_FOLLOWER_ZOOM

        ## Garota (jogadora)
        add "images/love_laser/player.png" at ll_bob xpos int(ll_player_x) + 25 xanchor 0.5 ypos LL_PLAYER_FEET yanchor 1.0 zoom 0.8

        ## Resultado final
        if ll_finished:
            frame:
                align (0.5, 0.5)
                xsize 540
                background Solid("#241c33")
                padding (28, 24)
                vbox:
                    spacing 16
                    text "O sinal tocou!" size 28 color "#ff7ab8" xalign 0.5
                    text "Pontuação final: [ll_score]" size 22 color "#ffd166" xalign 0.5
                    text "Meninas conquistadas: [ll_conquered]" size 18 color "#e8ddf5" xalign 0.5
                    text "Especiais (★): [ll_special]" size 18 color "#e8ddf5" xalign 0.5
                    hbox:
                        xalign 0.5
                        spacing 20
                        textbutton "Jogar de novo" action Function(ll_start)
                        textbutton "Voltar" action Return()

        timer 0.05 repeat True action Function(ll_tick)


label love_laser:
    $ ll_start()
    $ screen_transition(tr_minigame)
    call screen love_laser_screen
    $ screen_transition(tr_minigame)
    return
