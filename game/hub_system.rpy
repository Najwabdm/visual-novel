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

    def open_door_menu():
        renpy.show_screen("door_menu_screen")
        renpy.restart_interaction()

    def open_sleep_confirm():
        renpy.show_screen("sleep_confirm_screen")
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
            "text": "Você achou um cupom de loja de cartas no bolso do casaco: R$ 10.",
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


## ============================================================
##  HUD compacto (flutua no canto, sem tampar a arte)
## ============================================================
screen hub_hud():
    style_prefix "custom"
    $ per = period_for(clock_minutes)

    frame:
        xpos 14 ypos 12
        background Solid("#120d1eb8")
        padding (14, 8)

        hbox:
            spacing 14
            yalign 0.5

            text "Dia [day]" size 15 color "#f3e6ff" yalign 0.5
            text "[per] [clock_text(clock_minutes)]" size 15 color "#e8ddf5" yalign 0.5
            text "R$ [money]" size 15 color "#ffd166" yalign 0.5

            hbox:
                spacing 4
                yalign 0.5
                text "Energia" size 11 color "#9d8fb8" yalign 0.5
                bar value StaticValue(energy, max_energy) xsize 60 ysize 8 yalign 0.5 left_bar Solid("#5fd38d") right_bar Solid("#2a2435")

            hbox:
                spacing 4
                yalign 0.5
                text "Estresse" size 11 color "#9d8fb8" yalign 0.5
                bar value StaticValue(stress, 100) xsize 60 ysize 8 yalign 0.5 left_bar Solid("#e06a8a") right_bar Solid("#2a2435")

            for name in residents:
                button:
                    background None
                    hover_background Solid("#2a1f3dcc")
                    padding (6, 2)
                    action Function(talk_to, name)
                    tooltip (name + " - conversar")
                    text "[name] [affinity.get(name, 0)]" size 13 color "#f0a6c2" hover_color "#ffffff" yalign 0.5


## Brilho rosa que pulsa ao passar o mouse sobre um ponto da arte.
image hotspot_glow = Animation("images/ui/hotspot_glow_a.png", 0.6, "images/ui/hotspot_glow_b.png", 0.6)


## ============================================================
##  Quarto (Hub principal) - point and click
## ============================================================
screen hub_screen():
    modal True
    fixed:
        at custom_zoom
        xysize (1280, 720)
        style_prefix "custom"

        $ per = period_for(clock_minutes)
        $ tip = GetTooltip()

        add PERIOD_BG_IMG[per]

        use hub_hud

        ## Computador (mesa e monitor, canto esquerdo)
        button:
            xpos 4 ypos 280 xysize (396, 416)
            background None
            hover_background Frame("hotspot_glow", 38, 38)
            action Function(open_computer)
            tooltip "Computador - abrir"

        ## Armário (armários suspensos acima da cama)
        button:
            xpos 604 ypos 2 xysize (668, 160)
            background None
            hover_background Frame("hotspot_glow", 38, 38)
            action Function(open_wardrobe)
            tooltip "Armário - abrir"

        ## Cama
        button:
            xpos 682 ypos 420 xysize (570, 208)
            background None
            hover_background Frame("hotspot_glow", 38, 38)
            action Function(open_sleep_confirm)
            tooltip "Cama - dormir até amanhã"

        ## Mesa de cartas (criado-mudo com abajur)
        button:
            xpos 526 ypos 350 xysize (154, 262)
            background None
            hover_background Frame("hotspot_glow", 38, 38)
            action Function(open_card_table)
            tooltip "Mesa de Cartas - jogar (-5 energia)"

        ## Porta (cozinha / sair de casa)
        button:
            xpos 372 ypos 66 xysize (126, 548)
            background None
            hover_background Frame("hotspot_glow", 38, 38)
            action Function(open_door_menu)
            tooltip "Porta - cozinha ou sair de casa"

        ## Legenda do ponto sob o mouse; dica quando nada está sob o mouse
        if tip:
            frame:
                xalign 0.5 yalign 1.0 offset (0, -38)
                background Solid("#150f24ee")
                padding (18, 8)
                text tip size 18 color "#ffe9f5"
        else:
            text "Passe o mouse para explorar" size 12 color "#fff0f699" xalign 0.5 yalign 1.0 offset (0, -12)

        hbox:
            xalign 1.0 yalign 1.0 offset (-14, -10)
            spacing 14
            textbutton "+R$ 100" action SetVariable("money", money + 100) background None text_size 11 text_color "#ffffff44" text_hover_color "#ffffffcc"
            textbutton "Sair" action Return() background None text_size 11 text_color "#ffffff44" text_hover_color "#ffffffcc"


## ============================================================
##  Pop-up da porta: cozinha ou sair de casa
## ============================================================
screen door_menu_screen():
    modal True
    fixed:
        at custom_zoom
        xysize (1280, 720)
        style_prefix "custom"

        add Solid("#0b081299")

        frame:
            align (0.5, 0.5)
            background Solid("#1a1428f2")
            padding (34, 24)

            vbox:
                spacing 14
                xsize 300
                text "Porta" size 22 color "#ffe9f5" xalign 0.5

                textbutton "Ir para a Cozinha" action [Hide("door_menu_screen"), Function(ir_para_cozinha)] xalign 0.5 background None
                text "Crazy Cakes" size 12 color "#c9a26a" xalign 0.5

                textbutton "Sair de Casa" action [Hide("door_menu_screen"), Function(sair_de_casa)] xalign 0.5 background None
                text "praia, quiosque e garra" size 12 color "#8fb8cc" xalign 0.5

                null height 6
                textbutton "Fechar" action Hide("door_menu_screen") xalign 0.5 background None text_color "#9d8fb8" text_hover_color "#ffffff"


## ============================================================
##  Confirmação de dormir
## ============================================================
screen sleep_confirm_screen():
    modal True
    fixed:
        at custom_zoom
        xysize (1280, 720)
        style_prefix "custom"

        add Solid("#0b081299")

        frame:
            align (0.5, 0.5)
            background Solid("#1a1428f2")
            padding (34, 24)

            vbox:
                spacing 14
                xsize 340
                text "Dormir até amanhã?" size 22 color "#ffe9f5" xalign 0.5
                text ("A energia volta ao máximo e começa o dia " + str(day + 1) + ".") size 14 color "#cbbddb" xalign 0.5 text_align 0.5
                hbox:
                    xalign 0.5
                    spacing 26
                    textbutton "Dormir" action [Hide("sleep_confirm_screen"), Function(sleep_action)] background None
                    textbutton "Cancelar" action Hide("sleep_confirm_screen") background None text_color "#9d8fb8" text_hover_color "#ffffff"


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

                    text "Pacotes de cartas são comprados na Mesa de Cartas do quarto." size 13 color "#8f9db5" yalign 0.5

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
