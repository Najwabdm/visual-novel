## ============================================================
##  hub_system.rpy
##  Hub do quarto: HUD, relógio, energia, estresse, eventos
##  aleatórios e computador com sistema operacional interno.
##
##  Substitui a antiga room_screen provisória de cards_system.rpy.
##  Tudo usa placeholders (Solid/Text).
## ============================================================


init python:

    ## --------------------------------------------------------
    ##  Tempo / período do dia
    ## --------------------------------------------------------
    PERIOD_BG = {
        "Manhã":     "#2d3a4a",
        "Tarde":     "#4a3a2c",
        "Noite":     "#1c1b33",
        "Madrugada": "#0f0d1a",
    }

    PERIOD_BG_IMG = {
        "Manhã":     "images/bg_quarto_manha.png",
        "Tarde":     "images/bg_quarto_tarde.png",
        "Noite":     "images/bg_quarto_noite.png",
        "Madrugada": "images/bg_quarto_madrugada.png",
    }

    def period_for(minutes):
        h = (minutes // 60) % 24
        if 5 <= h < 12:
            return "Manhã"
        if 12 <= h < 18:
            return "Tarde"
        if 18 <= h < 23:
            return "Noite"
        return "Madrugada"

    def clock_text(minutes):
        return "%02d:%02d" % ((minutes // 60) % 24, minutes % 60)

    ## --------------------------------------------------------
    ##  Ações que gastam energia e avançam o relógio
    ## --------------------------------------------------------
    def advance_time(minutes, energy_cost=0, stress_delta=0, run_event=True):
        if energy_cost and store.energy < energy_cost:
            renpy.notify("Energia insuficiente. Durma para recuperar.")
            return False

        store.energy = max(0, store.energy - energy_cost)
        if stress_delta:
            store.stress = max(0, min(100, store.stress + stress_delta))

        new_time = store.clock_minutes + minutes
        if new_time >= 24 * 60:
            new_time = 24 * 60 - 1
            renpy.notify("Já é quase meia-noite. Hora de dormir.")
        store.clock_minutes = new_time

        renpy.restart_interaction()
        if run_event:
            maybe_trigger_event()
        return True

    def sleep_action():
        store.day += 1
        store.clock_minutes = 7 * 60
        store.energy = store.max_energy
        store.stress = max(0, store.stress - 25)
        renpy.notify("Você dormiu. Dia %d começou." % store.day)
        renpy.restart_interaction()
        maybe_trigger_event()

    def open_card_table():
        if advance_time(10, 5, run_event=False):
            renpy.show_screen("card_table_screen")
            renpy.restart_interaction()

    def open_computer():
        if advance_time(5, 0, run_event=False):
            renpy.show_screen("computer_screen")
            renpy.restart_interaction()

    def look_window():
        if advance_time(15, 2, run_event=True):
            renpy.notify("Você observa a rua por um tempo.")

    def try_door():
        if advance_time(10, 2, run_event=True):
            renpy.notify("A porta está trancada. O resto do prédio ainda não existe.")

    def talk_to(name):
        if advance_time(20, 5, stress_delta=-3, run_event=False):
            store.affinity[name] = min(100, store.affinity.get(name, 0) + 2)
            store.computer_messages.append("Você conversou com %s." % name)
            renpy.notify("Você conversou com %s. Afinidade +2." % name)
            renpy.restart_interaction()

    ## --------------------------------------------------------
    ##  Computador: trabalho, loja e mensagens
    ## --------------------------------------------------------
    def work_online():
        if not advance_time(60, 15, stress_delta=5, run_event=False):
            return
        ganho = renpy.random.randint(25, 45)
        store.money += ganho
        store.computer_messages.append("Você trabalhou online e ganhou R$ %d." % ganho)
        renpy.notify("Trabalho concluído: +R$ %d." % ganho)
        renpy.restart_interaction()

    def buy_pack_online():
        if store.money < PACK_PRICE:
            renpy.notify("Moedas insuficientes.")
            return
        if not advance_time(5, 0, run_event=False):
            return
        store.money -= PACK_PRICE
        store.unopened_packs += 1
        store.computer_messages.append("Você comprou um pacote de cartas na loja online.")
        renpy.notify("Pacote comprado! Abra na Mesa de Cartas.")
        renpy.restart_interaction()

    def open_pending_pack():
        if store.unopened_packs <= 0:
            return
        store.unopened_packs -= 1
        drawn = draw_pack()
        store.current_pack = drawn
        store.current_pack_flipped = [False] * len(drawn)
        for cid in drawn:
            add_card(cid)
        renpy.show_screen("pack_reveal_screen")
        renpy.restart_interaction()

    ## --------------------------------------------------------
    ##  Eventos aleatórios
    ##    periods    -> só aparece nesses períodos
    ##    min_day    -> só aparece a partir desse dia
    ##    resident   -> só aparece se o personagem mora no apê
    ##    effects    -> money / energy / stress / affinity
    ## --------------------------------------------------------
    HUB_EVENTS = [
        {
            "id": "noite_lia",
            "text": "Seu celular vibra. Lia pergunta: 'Ainda está acordado?'",
            "periods": ["Noite", "Madrugada"],
            "resident": "Lia",
            "effects": {"affinity": {"Lia": 4}, "stress": -5},
        },
        {
            "id": "cafe_lia",
            "text": "Lia aparece com uma caneca de café. 'Você precisa comer alguma coisa.'",
            "periods": ["Manhã"],
            "resident": "Lia",
            "effects": {"affinity": {"Lia": 2}, "energy": 10, "stress": -4},
        },
        {
            "id": "pacote_porta",
            "text": "Um pacote está no chão em frente à porta. Não tem remetente.",
            "periods": ["Manhã", "Tarde"],
            "effects": {"money": 15},
        },
        {
            "id": "barulho_vizinho",
            "text": "O interfone toca. Um vizinho reclama do barulho. Você desliga.",
            "periods": ["Noite"],
            "min_day": 2,
            "effects": {"stress": 6},
        },
        {
            "id": "passos_corredor",
            "text": "Você ouve passos no corredor. Eles param na sua porta e voltam.",
            "periods": ["Madrugada"],
            "effects": {"stress": 8},
        },
        {
            "id": "cupom_cartas",
            "text": "Cupom de desconto na loja de cartas: R$ 10 foram creditados na sua conta.",
            "periods": ["Tarde", "Noite"],
            "min_day": 2,
            "effects": {"money": 10},
        },
    ]

    def event_matches(ev):
        per = period_for(store.clock_minutes)
        if ev.get("periods") and per not in ev["periods"]:
            return False
        if store.day < ev.get("min_day", 1):
            return False
        if ev.get("resident") and ev["resident"] not in store.residents:
            return False
        return True

    def maybe_trigger_event():
        if store.pending_event is not None:
            return
        if renpy.random.random() > 0.35:
            return
        candidates = [ev for ev in HUB_EVENTS if event_matches(ev)]
        if not candidates:
            return
        store.pending_event = renpy.random.choice(candidates)
        renpy.show_screen("hub_event_screen")

    def close_event():
        ev = store.pending_event
        if ev:
            eff = ev.get("effects", {})
            store.money += eff.get("money", 0)
            store.energy = min(store.max_energy, store.energy + eff.get("energy", 0))
            store.stress = max(0, min(100, store.stress + eff.get("stress", 0)))
            for name, val in eff.get("affinity", {}).items():
                store.affinity[name] = min(100, store.affinity.get(name, 0) + val)
            store.computer_messages.append(ev["text"])
        store.pending_event = None
        renpy.restart_interaction()


## ============================================================
##  Estado do jogador (default = compatível com Save/Load)
## ============================================================
default day = 1
default clock_minutes = 8 * 60
default energy = 100
default max_energy = 100
default stress = 20
default residents = ["Lia"]
default affinity = {"Lia": 0}
default computer_messages = ["Bem-vindo ao LiaOS."]
default pending_event = None
default unopened_packs = 0


## ============================================================
##  HUD fixo (dia, período, dinheiro, barras)
## ============================================================
screen hub_hud():
    style_prefix "custom"
    $ per = period_for(clock_minutes)

    frame:
        xfill True
        yalign 0.0
        background Solid("#120f1a")
        padding (16, 8)

        hbox:
            spacing 22
            yalign 0.5

            text "Dia [day]" size 18 color "#cbbddb" yalign 0.5
            text "[per]  [clock_text(clock_minutes)]" size 18 color "#e8ddf5" yalign 0.5
            text "R$ [money]" size 18 color "#ffd166" yalign 0.5

            hbox:
                spacing 6
                yalign 0.5
                text "Energia" size 14 color "#9d8fb8" yalign 0.5
                bar value StaticValue(energy, max_energy) xsize 110 ysize 14 yalign 0.5 left_bar Solid("#5fd38d") right_bar Solid("#2a2435")

            hbox:
                spacing 6
                yalign 0.5
                text "Estresse" size 14 color "#9d8fb8" yalign 0.5
                bar value StaticValue(stress, 100) xsize 110 ysize 14 yalign 0.5 left_bar Solid("#e06a8a") right_bar Solid("#2a2435")

            for name in residents:
                text "[name] [affinity.get(name, 0)]" size 14 color "#f0a6c2" yalign 0.5


## ============================================================
##  Quarto (Hub principal)
## ============================================================
screen hub_screen():
    modal True
    fixed:
        at custom_zoom
        xysize (1280, 720)
        style_prefix "custom"

        $ per = period_for(clock_minutes)

        add PERIOD_BG_IMG[per]
        add Solid("#120f1a55")
        add Solid("#00000044") xysize (1280, 170) yalign 1.0

        use hub_hud

        text "O Quarto" size 26 color "#ffe9f5" xpos 24 ypos 60

        ## Janela
        button:
            xpos 40 ypos 120
            xysize (220, 140)
            background Solid("#2a3a52" if per in ("Noite", "Madrugada") else "#7fb6d9")
            action Function(look_window)
            vbox:
                align (0.5, 0.5)
                text "Janela" size 18 color "#e8ddf5" xalign 0.5
                text "olhar" size 13 color "#3a4a5a" xalign 0.5

        ## Guarda-roupa
        button:
            xpos 330 ypos 120
            xysize (230, 150)
            background Solid("#33253f")
            action Function(open_wardrobe)
            vbox:
                align (0.5, 0.5)
                spacing 6
                text "Guarda-roupa" size 20 color "#cbbddb" xalign 0.5
                text "se vestir e vestir a Lia" size 13 color "#9d8fb8" xalign 0.5

        ## Cama
        button:
            xpos 40 ypos 300
            xysize (260, 220)
            background Solid("#241c33")
            action Function(sleep_action)
            vbox:
                align (0.5, 0.5)
                spacing 6
                text "Cama" size 22 color "#cbbddb" xalign 0.5
                text "dormir até amanhã" size 13 color "#9d8fb8" xalign 0.5

        ## Mesa de cartas
        button:
            xpos 330 ypos 300
            xysize (260, 220)
            background Solid("#2a2233")
            action Function(open_card_table)
            vbox:
                align (0.5, 0.5)
                spacing 6
                text "Mesa" size 22 color "#cbbddb" xalign 0.5
                text "de Cartas" size 18 color "#9d8fb8" xalign 0.5
                text "-5 energia" size 13 color "#6f6388" xalign 0.5

        ## Computador
        button:
            xpos 620 ypos 300
            xysize (260, 220)
            background Solid("#1e2a3a")
            action Function(open_computer)
            vbox:
                align (0.5, 0.5)
                spacing 6
                text "Computador" size 22 color "#cbbddb" xalign 0.5
                text "trabalho, loja, roupas, jogos" size 13 color "#9d8fb8" xalign 0.5

        ## Outros lugares: cozinha e sair de casa
        hbox:
            xpos 40 ypos 560
            spacing 20

            button:
                xysize (300, 100)
                background Solid("#3a3324")
                action Function(ir_para_cozinha)
                vbox:
                    align (0.5, 0.5)
                    spacing 4
                    text "Ir para a Cozinha" size 20 color "#ffe1b0" xalign 0.5
                    text "Crazy Cakes" size 13 color "#c9a26a" xalign 0.5

            button:
                xysize (300, 100)
                background Solid("#234a63")
                action Function(sair_de_casa)
                vbox:
                    align (0.5, 0.5)
                    spacing 4
                    text "Sair de Casa" size 20 color "#bfe6ff" xalign 0.5
                    text "praia" size 13 color "#8fb8cc" xalign 0.5

        ## Moradores (pontos clicáveis)
        for i, name in enumerate(residents):
            button:
                xpos 930 ypos (300 + i * 140)
                xysize (200, 120)
                background Solid("#3a2333")
                action Function(talk_to, name)
                vbox:
                    align (0.5, 0.5)
                    spacing 4
                    text name size 20 color "#f0a6c2" xalign 0.5
                    text "conversar" size 13 color "#9d8fb8" xalign 0.5

        hbox:
            xalign 0.5 yalign 1.0 offset (0, -16)
            spacing 26
            textbutton "+100 moedas (teste)" action SetVariable("money", money + 100)
            textbutton "Sair do jogo" action Return()


## ============================================================
##  Tela de evento aleatório
## ============================================================
screen hub_event_screen():
    modal True
    fixed:
        at custom_zoom
        xysize (1280, 720)
        style_prefix "custom"
        add Solid("#000000aa")

        if pending_event:
            frame:
                align (0.5, 0.5)
                xsize 620
                background Solid("#241c33")
                padding (28, 24)
                vbox:
                    spacing 18
                    text "Acontecimento" size 24 color "#ffd166"
                    text (pending_event["text"]) size 18 color "#e8ddf5"
                    textbutton "Continuar" action [Function(close_event), Hide("hub_event_screen")] xalign 0.5


## ============================================================
##  Computador (sistema operacional interno)
## ============================================================
screen computer_screen():
    modal True
    fixed:
        at custom_zoom
        xysize (1280, 720)
        style_prefix "custom"

        ## Papel de parede e luz do pacote MDRG
        add Solid("#0b0a12")
        add "images/mdrg/01_wallpaper_820x560.png" xysize (1280, 874) align (0.5, 0.5)
        add Solid("#120f1a99")

        frame:
            align (0.5, 0.5)
            xysize (980, 660)
            background Solid("#1a1428dd")
            padding (16, 12)

            vbox:
                spacing 8

                hbox:
                    spacing 16
                    add "images/mdrg/14_barra_titulo_mdrg.png" zoom 0.8 yalign 0.5
                    text "LiaOS" size 20 color "#8fc7ff" yalign 0.5
                    text "Energia: [energy]/[max_energy]" size 14 color "#c8b6dd" yalign 0.5
                    text "R$ [money]" size 14 color "#ffd166" yalign 0.5
                    textbutton "Sair" action Hide("computer_screen") xalign 1.0

                hbox:
                    spacing 12
                    button:
                        action SetVariable("computer_tab", "inicio")
                        background Solid("#5b3f86" if computer_tab == "inicio" else "#2a1f3d")
                        hover_background Solid("#6d4da0")
                        padding (8, 4)
                        add "images/mdrg/02_icon_inicio.png" fit "contain" xysize (92, 78)
                    button:
                        action SetVariable("computer_tab", "roupas")
                        background Solid("#5b3f86" if computer_tab == "roupas" else "#2a1f3d")
                        hover_background Solid("#6d4da0")
                        padding (8, 4)
                        add "images/mdrg/03_icon_loja_roupas.png" fit "contain" xysize (92, 78)
                    button:
                        action SetVariable("computer_tab", "jogos")
                        background Solid("#5b3f86" if computer_tab == "jogos" else "#2a1f3d")
                        hover_background Solid("#6d4da0")
                        padding (8, 4)
                        add "images/mdrg/04_icon_jogos.png" fit "contain" xysize (92, 78)

                    text "Pacotes guardados: [unopened_packs]" size 14 color "#c8b6dd" yalign 0.5

                frame:
                    xfill True
                    ysize 456
                    background Solid("#0f1929dd")
                    padding (12, 10)

                    if computer_tab == "inicio":
                        vbox:
                            spacing 12
                            hbox:
                                spacing 12
                                textbutton "Trabalhar (1h, -15 energia)" action Function(work_online)
                                textbutton "Loja de Cartas (-R$ [PACK_PRICE])" action Function(buy_pack_online)

                            frame:
                                xfill True
                                ysize 340
                                background Solid("#0b1320")
                                padding (12, 10)
                                vbox:
                                    spacing 10
                                    text "Mensagens" size 18 color "#cbbddb"
                                    vpgrid:
                                        cols 1
                                        spacing 8
                                        ysize 260
                                        scrollbars "vertical"
                                        mousewheel True
                                        for msg in reversed(computer_messages):
                                            text msg size 15 color "#c8d6e8"

                    elif computer_tab == "roupas":
                        vbox:
                            spacing 6
                            text "Loja de Roupas" size 18 color "#cbbddb"
                            text "Para você e para a Lia. As roupas compradas ficam no guarda-roupa do quarto." size 13 color "#9d8fb8"

                            vpgrid:
                                cols 2
                                spacing 10
                                xfill True
                                ysize 370
                                scrollbars "vertical"
                                mousewheel True

                                for cid in CLOTHES_SHOP_IDS:
                                    $ item = CLOTHES_DB[cid]
                                    frame:
                                        xsize 438
                                        background Solid("#131d2e")
                                        padding (10, 8)
                                        hbox:
                                            spacing 10
                                            add Solid(item["color"]) xysize (34, 34) yalign 0.5
                                            vbox:
                                                spacing 2
                                                text item["name"] size 15 color "#e8ddf5"
                                                text (SLOT_LABELS[item["slot"]] + " - " + item["style"]) size 12 color STYLE_COLORS[item["style"]]
                                            if cid in clothes_owned:
                                                text "Já tem" size 14 color "#5fd38d" yalign 0.5
                                            else:
                                                textbutton ("R$ " + str(item["price"])) action Function(buy_clothing, cid) yalign 0.5

                    elif computer_tab == "jogos":
                        frame:
                            xfill True
                            background Solid("#131d2e")
                            padding (16, 14)
                            hbox:
                                spacing 16
                                vbox:
                                    spacing 6
                                    text "Love Laser" size 20 color "#ff9ec4"
                                    text "Minigame arcade: use o laser rosa para conquistar os meninos do corredor antes do sinal tocar." size 14 color "#cbbddb" xsize 600
                                    text "Mouse: mover e segurar para atirar. ESPAÇO: Super Laser." size 13 color "#9d8fb8"
                                textbutton "Jogar Love Laser" action [Hide("computer_screen"), CallInNewContext("love_laser")] yalign 0.5
