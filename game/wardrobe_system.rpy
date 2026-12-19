## ============================================================
##  wardrobe_system.rpy
##  Guarda-roupa: minigame de se vestir e de vestir a Lia.
##  O protagonista não tem sexo definido: dá para escolher
##  penteado, cor de cabelo, tom de pele e roupas variadas.
##  A loja de roupas fica no computador (computer_screen).
##  Tudo usa placeholders (Solid/Text).
## ============================================================


init python:

    ## --------------------------------------------------------
    ##  Slots de roupa avaliados no desafio
    ## --------------------------------------------------------
    WARDROBE_SLOTS = [
        ("top",    "Parte de cima"),
        ("bottom", "Parte de baixo"),
        ("shoes",  "Calçados"),
        ("extra",  "Acessório"),
    ]

    SLOT_LABELS = dict(WARDROBE_SLOTS)

    ## --------------------------------------------------------
    ##  Personalização: penteados, cores de cabelo e pele
    ## --------------------------------------------------------
    HAIR_STYLES = [
        ("curto",    "Curto"),
        ("medio",    "Médio"),
        ("longo",    "Longo"),
        ("coque",    "Coque"),
        ("rabo",     "Rabo de cavalo"),
        ("trancas",  "Tranças"),
        ("cacheado", "Cacheado"),
        ("moicano",  "Moicano"),
        ("calvo",    "Calvo"),
    ]

    HAIR_COLORS = [
        "#2f2a44", "#6b4226", "#d9b36c", "#f08fb0",
        "#8fc7ff", "#e8e8e8", "#a06aff", "#5fd38d",
    ]

    SKIN_TONES = [
        "#f7e3d8", "#f2d3c2", "#e0b090", "#b07a52", "#7a4a2e",
    ]

    ## --------------------------------------------------------
    ##  Estilos do desafio do dia
    ## --------------------------------------------------------
    STYLES = ["Casual", "Elegante", "Romântico", "Esportivo", "Sombrio"]

    STYLE_COLORS = {
        "Casual":    "#8fb9ff",
        "Elegante":  "#c9a0ff",
        "Romântico": "#ff9ec4",
        "Esportivo": "#6fdc9c",
        "Sombrio":   "#9d8fb8",
    }

    ## --------------------------------------------------------
    ##  Banco de roupas
    ##    price 0 -> já vem com o jogador
    ## --------------------------------------------------------
    CLOTHES_DB = {
        ## Parte de cima
        "top_tee":    {"name": "Camiseta branca",  "slot": "top",    "style": "Casual",    "price": 0,  "color": "#e6e1ef"},
        "top_hoodie": {"name": "Moletom escuro",   "slot": "top",    "style": "Casual",    "price": 25, "color": "#3e3a55"},
        "top_jacket": {"name": "Jaqueta jeans",    "slot": "top",    "style": "Casual",    "price": 30, "color": "#4a6a9a"},
        "top_blouse": {"name": "Blusa de renda",   "slot": "top",    "style": "Romântico", "price": 35, "color": "#f0a6c2"},
        "top_blazer": {"name": "Blazer",           "slot": "top",    "style": "Elegante",  "price": 40, "color": "#26334a"},
        "top_shirt":  {"name": "Camisa de botão",  "slot": "top",    "style": "Elegante",  "price": 30, "color": "#dfe6f2"},
        "top_jersey": {"name": "Camisa esportiva", "slot": "top",    "style": "Esportivo", "price": 30, "color": "#3aa675"},
        "top_tank":   {"name": "Regata",           "slot": "top",    "style": "Esportivo", "price": 20, "color": "#2f6f8f"},
        "top_dark":   {"name": "Colete sombrio",   "slot": "top",    "style": "Sombrio",   "price": 35, "color": "#221c2c"},

        ## Parte de baixo
        "bottom_jeans":  {"name": "Calça jeans",        "slot": "bottom", "style": "Casual",    "price": 0,  "color": "#3b5d86"},
        "bottom_shortjeans": {"name": "Short jeans",    "slot": "bottom", "style": "Casual",    "price": 25, "color": "#5a7aa8"},
        "bottom_skirt":  {"name": "Saia rodada",        "slot": "bottom", "style": "Romântico", "price": 30, "color": "#d97fa3"},
        "bottom_slacks": {"name": "Calça social",       "slot": "bottom", "style": "Elegante",  "price": 35, "color": "#2c2c38"},
        "bottom_shorts": {"name": "Short esportivo",    "slot": "bottom", "style": "Esportivo", "price": 25, "color": "#2f7d5e"},
        "bottom_cargo":  {"name": "Calça cargo",        "slot": "bottom", "style": "Esportivo", "price": 30, "color": "#4a5a3a"},
        "bottom_dark":   {"name": "Saia longa escura",  "slot": "bottom", "style": "Sombrio",   "price": 30, "color": "#2a2233"},
        "bottom_black":  {"name": "Calça preta",        "slot": "bottom", "style": "Sombrio",   "price": 30, "color": "#1a1a22"},

        ## Calçados
        "shoes_sneakers": {"name": "Tênis branco", "slot": "shoes", "style": "Casual",    "price": 0,  "color": "#e8e8e8"},
        "shoes_sandals":  {"name": "Sandália",     "slot": "shoes", "style": "Casual",    "price": 20, "color": "#c9a27a"},
        "shoes_heels":    {"name": "Salto",        "slot": "shoes", "style": "Elegante",  "price": 30, "color": "#7a2f4a"},
        "shoes_boots":    {"name": "Botas",        "slot": "shoes", "style": "Sombrio",   "price": 30, "color": "#1d1a24"},
        "shoes_runners":  {"name": "Chuteira",     "slot": "shoes", "style": "Esportivo", "price": 25, "color": "#3aa675"},
        "shoes_mary":     {"name": "Sapatinho",    "slot": "shoes", "style": "Romântico", "price": 25, "color": "#e58fb0"},

        ## Acessórios
        "extra_glasses": {"name": "Óculos",        "slot": "extra", "style": "Elegante",  "price": 20, "color": "#8fc7ff"},
        "extra_scarf":   {"name": "Cachecol",      "slot": "extra", "style": "Romântico", "price": 20, "color": "#f08fb0"},
        "extra_cap":     {"name": "Boné",          "slot": "extra", "style": "Esportivo", "price": 20, "color": "#3aa675"},
        "extra_choker":  {"name": "Colar escuro",  "slot": "extra", "style": "Sombrio",   "price": 20, "color": "#a06aff"},
        "extra_fone":    {"name": "Fone de ouvido", "slot": "extra", "style": "Casual",    "price": 20, "color": "#555566"},
        "extra_hat":     {"name": "Chapéu",        "slot": "extra", "style": "Elegante",  "price": 20, "color": "#6b5a3e"},
        "extra_beanie":  {"name": "Gorro",         "slot": "extra", "style": "Casual",    "price": 20, "color": "#8a6fb0"},
    }

    CLOTHES_SHOP_IDS = [cid for cid, c in CLOTHES_DB.items() if c["price"] > 0]

    ## --------------------------------------------------------
    ##  Funções do guarda-roupa
    ## --------------------------------------------------------
    def wardrobe_outfit(who):
        if who == "Lia":
            return store.outfit_lia
        return store.outfit_player

    def wardrobe_char_name(who):
        if who == "Lia":
            return "Lia"
        return store.player_name

    def wardrobe_color(slot, item_id):
        if not item_id:
            return "#2e2740"
        return CLOTHES_DB[item_id]["color"]

    def wardrobe_equip(slot, item_id):
        wardrobe_outfit(store.wardrobe_target)[slot] = item_id
        renpy.restart_interaction()

    def wardrobe_set_field(field, value):
        wardrobe_outfit(store.wardrobe_target)[field] = value
        renpy.restart_interaction()

    def wardrobe_randomize(who=None):
        who = who or store.wardrobe_target
        outfit = wardrobe_outfit(who)
        for slot, _label in WARDROBE_SLOTS:
            options = [cid for cid, c in CLOTHES_DB.items()
                       if c["slot"] == slot and cid in store.clothes_owned]
            if slot == "extra":
                options.append(None)
            outfit[slot] = renpy.random.choice(options)
        renpy.restart_interaction()

    ## --------------------------------------------------------
    ##  Desafio do dia
    ##    Tema e personagem mudam a cada dia.
    ##    Acertar os 3 slots principais com o tema conclui o desafio.
    ## --------------------------------------------------------
    def wardrobe_challenge():
        theme = STYLES[(store.day - 1) % len(STYLES)]
        target = "Você" if store.day % 2 == 1 else "Lia"
        return theme, target

    def wardrobe_score(who, theme):
        outfit = wardrobe_outfit(who)
        hits = 0
        for slot in ("top", "bottom", "shoes"):
            cid = outfit.get(slot)
            if cid and CLOTHES_DB[cid]["style"] == theme:
                hits += 1
        return hits

    def wardrobe_finish():
        theme, target = wardrobe_challenge()
        hits = wardrobe_score(target, theme)
        if hits < 3:
            renpy.notify("%s ainda não combina com %s (%d/3)." % (wardrobe_char_name(target), theme, hits))
            return
        if store.wardrobe_done_day == store.day:
            renpy.notify("Desafio de hoje já foi concluído.")
            return
        extra = wardrobe_outfit(target).get("extra")
        bonus = 5 if (extra and CLOTHES_DB[extra]["style"] == theme) else 0
        reward = 15 + bonus
        store.wardrobe_done_day = store.day
        store.money += reward
        store.affinity["Lia"] = min(100, store.affinity.get("Lia", 0) + 3)
        store.stress = max(0, store.stress - 2)
        store.computer_messages.append(
            "Desafio de estilo concluído: %s combinou com %s." % (wardrobe_char_name(target), theme))
        renpy.notify("Desafio concluído! +R$ %d, afinidade da Lia +3." % reward)
        renpy.restart_interaction()

    ## --------------------------------------------------------
    ##  Loja online de roupas (usada no computador)
    ## --------------------------------------------------------
    def buy_clothing(item_id):
        if item_id in store.clothes_owned:
            return
        item = CLOTHES_DB[item_id]
        if store.money < item["price"]:
            renpy.notify("Moedas insuficientes.")
            return
        if not advance_time(5, 0, run_event=False):
            return
        store.money -= item["price"]
        store.clothes_owned.add(item_id)
        store.computer_messages.append("Você comprou '%s' na loja online." % item["name"])
        renpy.notify("%s comprado! Já está no guarda-roupa." % item["name"])
        renpy.restart_interaction()

    ## --------------------------------------------------------
    ##  Abrir o guarda-roupa a partir do quarto
    ## --------------------------------------------------------
    def open_wardrobe():
        if advance_time(5, 0, run_event=False):
            renpy.show_screen("wardrobe_screen")
            renpy.restart_interaction()


## ============================================================
##  Estado (default = compatível com Save/Load)
## ============================================================
default clothes_owned = {
    "top_tee", "top_hoodie",
    "bottom_jeans", "bottom_skirt",
    "shoes_sneakers", "shoes_mary",
}
default outfit_player = {
    "hair": "curto", "hair_color": "#2f2a44", "skin": "#f2d3c2",
    "top": "top_tee", "bottom": "bottom_jeans", "shoes": "shoes_sneakers", "extra": None,
}
default outfit_lia = {
    "hair": "longo", "hair_color": "#f08fb0", "skin": "#f7e3d8",
    "top": "top_hoodie", "bottom": "bottom_skirt", "shoes": "shoes_mary", "extra": None,
}
default wardrobe_target = "Você"
default wardrobe_done_day = 0
default computer_tab = "inicio"


## ============================================================
##  Tela do Guarda-roupa
## ============================================================
screen wardrobe_screen():
    modal True
    fixed:
        at custom_zoom
        xysize (1280, 720)
        style_prefix "custom"

        $ theme, target = wardrobe_challenge()
        $ outfit = wardrobe_outfit(wardrobe_target)
        $ who_label = wardrobe_char_name(wardrobe_target)
        $ hair_style = outfit.get("hair", "curto")
        $ hair_color = outfit.get("hair_color", "#2f2a44")
        $ skin_tone = outfit.get("skin", "#f2d3c2")

        add "images/bg_guarda_roupa.png"
        add Solid("#17121f66")

        ## Topo
        frame:
            xfill True
            yalign 0.0
            ysize 56
            background Solid("#120f1a")
            padding (16, 10)

            fixed:
                hbox:
                    xalign 0.0
                    yalign 0.5
                    spacing 16
                    text "Guarda-roupa" size 24 color "#cbbddb" yalign 0.5
                    textbutton "Você" action SetVariable("wardrobe_target", "Você") text_size 18 yalign 0.5
                    textbutton "Lia" action SetVariable("wardrobe_target", "Lia") text_size 18 yalign 0.5
                    textbutton "Nome/pronomes" action Show("customize_screen", None, False) text_size 18 yalign 0.5
                    text (("Desafio: " + wardrobe_char_name(target) + " de " + theme)) size 15 color STYLE_COLORS[theme] yalign 0.5
                    if wardrobe_done_day == day:
                        text "concluído" size 14 color "#5fd38d" yalign 0.5

                frame:
                    xalign 1.0
                    yalign 0.5
                    background Solid("#3a2333")
                    padding (16, 4)
                    textbutton "Fechar" action Hide("wardrobe_screen") text_size 18

        ## Prévia do personagem (placeholders)
        frame:
            xpos 40 ypos 90
            xysize (420, 590)
            background Solid("#20192b")
            padding (20, 16)

            vbox:
                spacing 12
                xalign 0.5

                hbox:
                    spacing 10
                    xalign 0.5
                    text who_label size 22 color "#e8ddf5" yalign 0.5
                    if wardrobe_target == "Você":
                        text ("(" + player_pronouns + ")") size 13 color "#9d8fb8" yalign 0.5
                    text ("Estilo do tema: " + str(wardrobe_score(wardrobe_target, theme)) + "/3") size 14 color "#9d8fb8" yalign 0.5

                fixed:
                    xysize (340, 420)
                    xalign 0.5

                    add Solid("#00000033") xpos 60 ypos 404 xysize (220, 14)

                    ## Cabeça
                    add Solid(skin_tone) xpos 125 ypos 42 xysize (90, 90)
                    add Solid("#1c1626") xpos 142 ypos 80 xysize (14, 10)
                    add Solid("#1c1626") xpos 184 ypos 80 xysize (14, 10)

                    ## Penteado (blocos coloridos)
                    if hair_style == "curto":
                        add Solid(hair_color) xpos 113 ypos 22 xysize (114, 32)
                    elif hair_style == "medio":
                        add Solid(hair_color) xpos 113 ypos 22 xysize (114, 32)
                        add Solid(hair_color) xpos 113 ypos 44 xysize (16, 62)
                        add Solid(hair_color) xpos 211 ypos 44 xysize (16, 62)
                    elif hair_style == "longo":
                        add Solid(hair_color) xpos 113 ypos 22 xysize (114, 32)
                        add Solid(hair_color) xpos 110 ypos 40 xysize (19, 156)
                        add Solid(hair_color) xpos 211 ypos 40 xysize (19, 156)
                    elif hair_style == "coque":
                        add Solid(hair_color) xpos 113 ypos 22 xysize (114, 32)
                        add Solid(hair_color) xpos 155 ypos 0 xysize (30, 28)
                    elif hair_style == "rabo":
                        add Solid(hair_color) xpos 113 ypos 22 xysize (114, 32)
                        add Solid(hair_color) xpos 219 ypos 46 xysize (24, 84)
                    elif hair_style == "trancas":
                        add Solid(hair_color) xpos 113 ypos 22 xysize (114, 32)
                        add Solid(hair_color) xpos 111 ypos 52 xysize (16, 96)
                        add Solid(hair_color) xpos 213 ypos 52 xysize (16, 96)
                    elif hair_style == "cacheado":
                        add Solid(hair_color) xpos 113 ypos 22 xysize (114, 32)
                        add Solid(hair_color) xpos 103 ypos 40 xysize (26, 30)
                        add Solid(hair_color) xpos 103 ypos 72 xysize (20, 24)
                        add Solid(hair_color) xpos 211 ypos 40 xysize (26, 30)
                        add Solid(hair_color) xpos 217 ypos 72 xysize (20, 24)
                    elif hair_style == "moicano":
                        add Solid(hair_color) xpos 150 ypos 4 xysize (40, 50)
                    ## "calvo" não desenha cabelo

                    ## Roupa
                    add Solid(wardrobe_color("top", outfit.get("top"))) xpos 95 ypos 142 xysize (150, 140)
                    add Solid(wardrobe_color("bottom", outfit.get("bottom"))) xpos 100 ypos 282 xysize (140, 100)
                    add Solid(wardrobe_color("shoes", outfit.get("shoes"))) xpos 100 ypos 384 xysize (62, 24)
                    add Solid(wardrobe_color("shoes", outfit.get("shoes"))) xpos 178 ypos 384 xysize (62, 24)

                    ## Acessório
                    if outfit.get("extra"):
                        add Solid(wardrobe_color("extra", outfit.get("extra"))) xpos 119 ypos 62 xysize (102, 14)
                    else:
                        text "sem acessório" size 11 color "#5a4f75" xalign 0.5 ypos 448

                hbox:
                    spacing 14
                    xalign 0.5
                    textbutton "Aleatório" action Function(wardrobe_randomize)
                    textbutton "Concluir desafio" action Function(wardrobe_finish)

        ## Personalização e escolha das roupas
        frame:
            xpos 480 ypos 90
            xysize (760, 590)
            background Solid("#20192b")
            padding (16, 14)

            vbox:
                spacing 8

                ## Penteados
                hbox:
                    spacing 6
                    text "Cabelo" size 14 color "#9d8fb8" yalign 0.5 xsize 54
                    for hid, hname in HAIR_STYLES:
                        textbutton hname action Function(wardrobe_set_field, "hair", hid) text_size 13 selected (hair_style == hid)

                ## Cor do cabelo
                hbox:
                    spacing 6
                    text "Cor do cabelo" size 14 color "#9d8fb8" yalign 0.5 xsize 108
                    for hc in HAIR_COLORS:
                        button:
                            xysize (26, 26)
                            background Solid(hc)
                            action Function(wardrobe_set_field, "hair_color", hc)
                        if hair_color == hc:
                            text "▲" size 10 color "#ffffff" yalign 0.5

                ## Tom de pele
                hbox:
                    spacing 6
                    text "Pele" size 14 color "#9d8fb8" yalign 0.5 xsize 108
                    for st in SKIN_TONES:
                        button:
                            xysize (26, 26)
                            background Solid(st)
                            action Function(wardrobe_set_field, "skin", st)
                        if skin_tone == st:
                            text "▲" size 10 color "#ffffff" yalign 0.5

                vpgrid:
                    cols 3
                    spacing 8
                    xfill True
                    ysize 430
                    scrollbars "vertical"
                    mousewheel True

                    for slot, slot_label in WARDROBE_SLOTS:
                        vbox:
                            spacing 6
                            xsize 232
                            text slot_label size 16 color "#9d8fb8"

                            for cid, item in CLOTHES_DB.items():
                                if item["slot"] == slot and cid in clothes_owned:
                                    button:
                                        xfill True
                                        action Function(wardrobe_equip, slot, cid)
                                        background Solid(("#3a2f4d" if outfit.get(slot) == cid else "#2a2233"))
                                        padding (8, 6)
                                        hbox:
                                            spacing 8
                                            add Solid(item["color"]) xysize (24, 24) yalign 0.5
                                            vbox:
                                                text item["name"] size 14 color "#e8ddf5"
                                                text item["style"] size 11 color STYLE_COLORS[item["style"]]

                            if slot == "extra":
                                textbutton "Tirar acessório" action Function(wardrobe_equip, slot, None) text_size 14
