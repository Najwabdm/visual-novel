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
    ##  Conta semanal: aluguel + manutenção da Lia
    ## --------------------------------------------------------
    BILL_RENT = 70
    BILL_MAINTENANCE = 30
    BILL_TOTAL = BILL_RENT + BILL_MAINTENANCE
    BILL_LATE_FEE = 15
    BILL_POWER_MAX_ENERGY = 70
    BILL_INTERNET_LATE_DAYS = 3

    def bill_total_due():
        return BILL_TOTAL + BILL_LATE_FEE * store.bill_days_late

    def bill_internet_cut():
        return store.bill_due and store.bill_days_late >= BILL_INTERNET_LATE_DAYS

    def pay_bill():
        amount = bill_total_due()
        if store.money < amount:
            renpy.notify("Dinheiro insuficiente. Faltam R$ %d." % (amount - store.money))
            return
        store.money -= amount
        store.bill_due = False
        store.bill_days_late = 0
        store.max_energy = 100
        store.next_bill_day += 7
        store.stress = max(0, store.stress - 6)
        store.computer_messages.append("Você pagou aluguel e manutenção (R$ %d). Próxima conta no dia %d." % (amount, store.next_bill_day))
        renpy.notify("Contas pagas: -R$ %d." % amount)
        renpy.hide_screen("bill_screen")
        renpy.restart_interaction()

    def open_bill():
        renpy.show_screen("bill_screen")
        renpy.restart_interaction()

    def defer_bill():
        renpy.hide_screen("bill_screen")
        renpy.notify("Conta adiada. A multa sobe R$ %d por dia de atraso." % BILL_LATE_FEE)
        renpy.restart_interaction()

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

        old_per = period_for(store.clock_minutes)
        new_time = store.clock_minutes + minutes
        if new_time >= 24 * 60:
            new_time = 24 * 60 - 1
            renpy.notify("Já é quase meia-noite. Hora de dormir.")
        store.clock_minutes = new_time
        if period_for(store.clock_minutes) != old_per:
            screen_transition(tr_room)

        renpy.restart_interaction()
        if run_event:
            maybe_trigger_event()
        return True

    def sleep_action():
        old_per = period_for(store.clock_minutes)
        store.day += 1
        store.clock_minutes = 7 * 60
        if period_for(store.clock_minutes) != old_per:
            screen_transition(tr_room)

        ## Conta vencendo ou atrasada
        if store.bill_due:
            store.bill_days_late += 1
            store.stress = min(100, store.stress + 8)
            if store.bill_days_late == 1:
                store.max_energy = BILL_POWER_MAX_ENERGY
                store.energy = min(store.energy, store.max_energy)
                store.computer_messages.append("Luz cortada: conta atrasada. Energia máxima caiu para %d." % BILL_POWER_MAX_ENERGY)
            elif store.bill_days_late == BILL_INTERNET_LATE_DAYS:
                store.computer_messages.append("Internet cortada: sem trabalho online até pagar a conta.")
            store.computer_messages.append("Conta atrasada há %d dia(s). Total: R$ %d." % (store.bill_days_late, bill_total_due()))
        elif store.day >= store.next_bill_day:
            store.bill_due = True
            store.bill_days_late = 0
            store.computer_messages.append("Nova conta: aluguel R$ %d + manutenção R$ %d = R$ %d. Vence hoje." % (BILL_RENT, BILL_MAINTENANCE, bill_total_due()))

        store.energy = store.max_energy
        store.stress = max(0, store.stress - (10 if store.bill_due else 25))
        renpy.notify("Você dormiu. Dia %d começou." % store.day)
        renpy.restart_interaction()
        if store.bill_due:
            renpy.show_screen("bill_screen")
            renpy.restart_interaction()
        maybe_trigger_event()

    def open_card_table():
        if advance_time(10, 5, run_event=False):
            open_place("card_table_screen", tr_minigame)

    def open_computer():
        if advance_time(5, 0, run_event=False):
            open_place("computer_screen", tr_minigame)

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

    ## Lia (Sayaka 2.0): uniforme escolar no quarto, roupa casual
    ## nos eventos. A expressão muda conforme a afinidade.
    def lia_sprite(context="room"):
        aff = store.affinity.get("Lia", 0)
        if context == "room":
            if aff < 25:
                return "images/lia/school_angry.png"
            if aff < 60:
                return "images/lia/school_thinking.png"
            if aff < 85:
                return "images/lia/school_happy.png"
            return "images/lia/school_embarrassed.png"
        if aff < 25:
            return "images/lia/idle_angry.png"
        if aff < 60:
            return "images/lia/thinking.png"
        if aff < 85:
            return "images/lia/idle_happy.png"
        return "images/lia/thinking_embarrassed.png"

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
        if bill_internet_cut():
            renpy.notify("Sem internet: a conta está atrasada há %d dias. Pague para voltar a trabalhar." % store.bill_days_late)
            return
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
default next_bill_day = 7
default bill_due = False
default bill_days_late = 0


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

            if bill_due:
                textbutton ("Conta R$ " + str(bill_total_due())) action Function(open_bill) background Solid("#4a1f2ecc") hover_background Solid("#7a2f47ee") padding (8, 2) text_size 13 text_color "#ff9ec4" text_hover_color "#ffffff" yalign 0.5
            else:
                text ("Aluguel: dia " + str(next_bill_day)) size 11 color "#9d8fb8" yalign 0.5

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

## Respiração leve da Lia (sprite da Sayaka 2.0).
transform lia_float:
    yoffset 0
    linear 1.8 yoffset -3
    linear 1.8 yoffset 0
    repeat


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

        ## Lia (moradora) - visual da Sayaka 2.0, clicável para conversar
        button:
            xpos 1000 ypos 232 xysize (270, 474)
            background None
            hover_background Frame("hotspot_glow", 38, 38)
            action Function(talk_to, "Lia")
            tooltip "Lia - conversar"
            add lia_sprite("room") at lia_float zoom 0.5 xalign 0.5 yalign 0.0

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
##  Conta da semana: aluguel + manutenção da Lia
## ============================================================
screen bill_screen():
    modal True
    fixed:
        at custom_zoom
        xysize (1280, 720)
        style_prefix "custom"

        add Solid("#0b0812bb")

        $ total = bill_total_due()

        frame:
            align (0.5, 0.5)
            xsize 620
            background Solid("#1a1428f5")
            padding (34, 26)

            vbox:
                spacing 12

                text "CONTA DA SEMANA" size 13 color "#ff9ec4" xalign 0.5
                text ("Aluguel e manutenção da Lia" if bill_days_late == 0 else "Conta atrasada") size 24 color "#ffe9f5" xalign 0.5

                frame:
                    xfill True
                    background Solid("#120d1eb0")
                    padding (16, 12)
                    vbox:
                        spacing 4
                        fixed:
                            xfill True
                            ysize 22
                            text "Aluguel do apartamento" size 16 color "#cbbddb" yalign 0.5
                            text ("R$ " + str(BILL_RENT)) size 16 color "#e8ddf5" xalign 1.0 yalign 0.5
                        fixed:
                            xfill True
                            ysize 22
                            text "Manutenção da Lia" size 16 color "#cbbddb" yalign 0.5
                            text ("R$ " + str(BILL_MAINTENANCE)) size 16 color "#e8ddf5" xalign 1.0 yalign 0.5
                        if bill_days_late > 0:
                            fixed:
                                xfill True
                                ysize 22
                                text ("Multa por atraso (" + str(bill_days_late) + " dia(s))") size 16 color "#e06a8a" yalign 0.5
                                text ("R$ " + str(BILL_LATE_FEE * bill_days_late)) size 16 color "#e06a8a" xalign 1.0 yalign 0.5
                        fixed:
                            xfill True
                            ysize 26
                            text "Total" size 18 color "#ffd166" yalign 0.5
                            text ("R$ " + str(total)) size 18 color "#ffd166" xalign 1.0 yalign 0.5

                text ("Seu dinheiro: R$ " + str(money)) size 15 color ("#5fd38d" if money >= total else "#ff9ec4") xalign 0.5

                if bill_days_late == 0:
                    text "Se não pagar hoje, cada dia de atraso soma R$ 15 de multa, +8 de estresse e corta a luz (energia máxima vai a 70). Depois de 3 dias, a internet cai e você não consegue trabalhar online." size 13 color "#9d8fb8" xalign 0.5 text_align 0.5
                else:
                    text ("Atraso: " + str(bill_days_late) + " dia(s). Luz cortada: energia máxima 70." + (" Internet cortada: sem trabalho online." if bill_days_late >= BILL_INTERNET_LATE_DAYS else " Em 3 dias de atraso a internet cai.")) size 13 color "#e06a8a" xalign 0.5 text_align 0.5

                if money >= total:
                    textbutton ("Pagar R$ " + str(total)) action Function(pay_bill) xalign 0.5
                else:
                    text ("Faltam R$ " + str(total - money) + ". Trabalhe no computador ou venda cartas na mesa.") size 14 color "#ff9ec4" xalign 0.5 text_align 0.5
                    textbutton ("Pagar R$ " + str(total)) action Function(pay_bill) sensitive False xalign 0.5

                textbutton "Deixar para depois" action Function(defer_bill) xalign 0.5 background None text_color "#9d8fb8" text_hover_color "#ffffff"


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
            if pending_event.get("resident") == "Lia":
                add lia_sprite("event") at lia_float xpos 110 ypos 210 zoom 0.5
            frame:
                align ((0.63, 0.5) if pending_event.get("resident") == "Lia" else (0.5, 0.5))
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
                    if bill_due:
                        textbutton ("Pagar conta R$ " + str(bill_total_due())) action Function(open_bill) background None text_size 13 text_color "#ff9ec4" text_hover_color "#ffffff" yalign 0.5
                    else:
                        text ("Aluguel: dia " + str(next_bill_day)) size 12 color "#9d8fb8" yalign 0.5
                    textbutton "Sair" action Function(close_place, "computer_screen", tr_minigame) xalign 1.0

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
                        vbox:
                            spacing 10
                            frame:
                                xfill True
                                background Solid("#131d2e")
                                padding (16, 12)
                                hbox:
                                    spacing 16
                                    vbox:
                                        spacing 4
                                        text "Love Laser" size 20 color "#ff9ec4"
                                        text "Minigame arcade: use o laser rosa para conquistar os meninos do corredor antes do sinal tocar." size 14 color "#cbbddb" xsize 600
                                        text "Mouse: mover e segurar para atirar. ESPAÇO: Super Laser." size 13 color "#9d8fb8"
                                    textbutton "Jogar Love Laser" action [Function(close_place, "computer_screen", tr_minigame), CallInNewContext("love_laser")] yalign 0.5
                            frame:
                                xfill True
                                background Solid("#131d2e")
                                padding (16, 12)
                                hbox:
                                    spacing 16
                                    vbox:
                                        spacing 4
                                        text "Colorir" size 20 color "#8fe3c8"
                                        text "Escolha uma cor e pinte desenhos fofos. Cada desenho concluído acalma o estresse." size 14 color "#cbbddb" xsize 600
                                        text "Clique nas áreas do desenho para pintar." size 13 color "#9d8fb8"
                                    textbutton "Abrir Colorir" action [Function(close_place, "computer_screen", tr_minigame), CallInNewContext("colorir")] yalign 0.5
