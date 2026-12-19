## ============================================================
##  cards_system.rpy
##  Mesa de Cartas, abertura de pacotes e Fichário.
##
##  Inspirado em "My Little Pony Card Opening" (Roblox) e nas
##  cartas físicas Kayou de My Little Pony:
##    - pacote de 5 cartas, sempre com pelo menos uma Rara+
##    - animação de rasgar o pacote e virar as cartas uma a uma
##    - cartas com moldura enfeitada, brilho holográfico e raridade
##    - raridades: R, U, SR, SSR e LSR
##
##  Como chamar:
##    - da história:   call screen card_table_screen
##    - do quarto:     Show("card_table_screen")
## ============================================================


init python:

    ## --------------------------------------------------------
    ##  Configuração geral
    ## --------------------------------------------------------
    PACK_PRICE = 50
    PACK_SIZE = 5
    BINDER_PER_PAGE = 6

    RARITY_ORDER = ["Comum", "Incomum", "Rara", "Épica", "Lendária"]

    RARITY_INFO = {
        "Comum": {
            "code": "R", "key": "r",
            "color": "#9fb4d8", "light": "#e2ebff", "ink": "#3a4a68",
            "weight": 100, "sell": 4,
            "frame": "images/cards/new/frame_r.png",
            "badge": "images/cards/new/badge_r.png",
        },
        "Incomum": {
            "code": "U", "key": "u",
            "color": "#49c9a8", "light": "#a8f0de", "ink": "#155e4e",
            "weight": 55, "sell": 10,
            "frame": "images/cards/new/frame_u.png",
            "badge": "images/cards/new/badge_u.png",
        },
        "Rara": {
            "code": "SR", "key": "sr",
            "color": "#4aa3ff", "light": "#aad6ff", "ink": "#174a86",
            "weight": 26, "sell": 25,
            "frame": "images/cards/new/frame_sr.png",
            "badge": "images/cards/new/badge_sr.png",
        },
        "Épica": {
            "code": "SSR", "key": "ssr",
            "color": "#a167ff", "light": "#d8b9ff", "ink": "#4a238c",
            "weight": 8, "sell": 70,
            "frame": "images/cards/new/frame_ssr.png",
            "badge": "images/cards/new/badge_ssr.png",
        },
        "Lendária": {
            "code": "LSR", "key": "lsr",
            "color": "#ffc83d", "light": "#ffea9e", "ink": "#7a5200",
            "weight": 2, "sell": 180,
            "frame": "images/cards/new/frame_lsr.png",
            "badge": "images/cards/new/badge_lsr.png",
        },
    }

    ## --------------------------------------------------------
    ##  Banco de dados das cartas
    ##    (id, nome, raridade, arte, descrição)
    ## --------------------------------------------------------
    CARD_DEFS = [
        ## --- Pôneis clássicas (arte do pacote original) ---
        ("c01", "Twilight Sparkle", "Épica", "images/cards/pony_twilight.png",
            "A pônei mais estudiosa de Ponyville. Sabe tudo sobre magia, menos como relaxar."),
        ("c02", "Rainbow Dash", "Rara", "images/cards/pony_rainbow.png",
            "Rápida, barulhenta e dona da nuvem mais estilosa do céu."),
        ("c03", "Pinkie Pie", "Rara", "images/cards/pony_pinkie.png",
            "Se você ouvir uma festa, provavelmente é ela. Se não ouvir, também é ela."),
        ("c04", "Fluttershy", "Rara", "images/cards/pony_fluttershy.png",
            "Fala baixinho e cuida de todo bicho que encontra. Cuidado com a cara de brava."),
        ("c05", "Rarity", "Rara", "images/cards/pony_rarity.png",
            "Costureira da alta sociedade. O vestido mais bonito é sempre o próximo."),
        ("c06", "Applejack", "Épica", "images/cards/pony_applejack.png",
            "Dona da fazenda Apple. Honesta até demais e forte como um trator."),
        ("c07", "As Mane 6", "Lendária", "images/cards/pony_mane6.png",
            "As seis amigas juntas. A amizade é literalmente a magia que salva Equestria."),

        ## --- Versões humanas (Equestria Girls) ---
        ("c08", "Twilight Sparkle", "Comum", "images/cards/pony_twilight_eg.png",
            "Twilight no mundo humano. Ainda anota tudo em cadernos."),
        ("c09", "Rainbow Dash", "Comum", "images/cards/pony_rainbow_eg.png",
            "Rainbow no mundo humano. Ainda aposta corrida com todo mundo."),
        ("c10", "Applejack", "Comum", "images/cards/pony_applejack_eg.png",
            "Cowgirl de chapéu e botas. Trabalha na lanchonete e nunca reclama do café."),
        ("c11", "Apple Bloom", "Rara", "images/cards/pony_applebloom_eg.png",
            "A caçula da família Apple, sempre inventando moda com as amigas."),
        ("c12", "Rarity", "Comum", "images/cards/pony_rarity_eg.png",
            "Estilista de olho roxo e óculos de armação. Nada de mau gosto por perto."),

        ## --- Pôneis geradas para a coleção ---
        ("c13", "Doctor Whooves", "Lendária", "images/cards/art/doctor_whooves.png",
            "Um pônei viajante do tempo com gravata-borboleta e um aparelho sônico. Adora um chá."),
        ("c14", "Rose", "Épica", "images/cards/art/rose.png",
            "A florista de Ponyville. Tem sempre uma rosa no cabelo e um sorriso no rosto."),
        ("c15", "Starlight Glimmer", "Lendária", "images/cards/art/starlight.png",
            "Unicórnio poderosa e cheia de histórias. Aprendeu que amizade se constrói aos poucos."),
        ("c16", "Trixie", "Lendária", "images/cards/art/trixie.png",
            "A grande e poderosa Trixie! Mágica de palco, chapéu estrelado e muita confiança."),
        ("c17", "Doctor Whooves & Rose", "Lendária", "images/cards/art/doctors_rose.png",
            "A dupla mais viajada de Equestria. Onde um vai, o outro vai junto."),
        ("c18", "Starlight & Trixie", "Lendária", "images/cards/art/starlight_trixie.png",
            "Melhores amigas improváveis: uma estuda magia, a outra vive dela."),
        ("c19", "Derpy Hooves", "Lendária", "images/cards/art/derpy.png",
            "A entregadora mais querida de Ponyville. Adora muffins e nunca desiste."),
        ("c20", "King Sombra", "Lendária", "images/cards/art/sombra.png",
            "O rei sombrio do Império de Cristal. Não é muito fã de festas."),
        ("c21", "Princesa Celestia", "Rara", "images/cards/art/celestia.png",
            "Governante de Equestria. Levanta o sol todo dia e ainda arruma tempo para chá."),
        ("c22", "Princesa Luna", "Épica", "images/cards/art/luna.png",
            "Guardiã da noite e dos sonhos. Fala como nos tempos antigos, mas tem bom coração."),
        ("c23", "Princesa Cadance", "Rara", "images/cards/art/cadance.png",
            "Princesa do Império de Cristal. Espalha amor por onde passa."),
        ("c24", "Nightmare Moon", "Épica", "images/cards/art/nightmare_moon.png",
            "A face sombria da Princesa Luna. Queria uma noite que durasse para sempre."),
        ("c25", "Discord", "Épica", "images/cards/art/discord.png",
            "Espírito do caos. Adora bagunçar as regras, mas tem um coração no lugar certo."),
        ("c26", "Rainha Chrysalis", "Épica", "images/cards/art/chrysalis.png",
            "Rainha dos changelings. Vive de disfarces e planos para dominar Equestria."),
        ("c27", "Lord Tirek", "Rara", "images/cards/art/tirek.png",
            "Centauro que rouba magia. Forte, velho e sempre com fome de poder."),
        ("c28", "Sunset Shimmer", "Épica", "images/cards/art/sunset_shimmer.png",
            "Unicórnio de coração quente e jaqueta de couro. Aprendeu a ser uma boa amiga."),
        ("c29", "Tempest Shadow", "Épica", "images/cards/art/tempest.png",
            "Guerreira de chifre quebrado. Já foi vilã, hoje luta para recuperar o que perdeu."),
        ("c30", "Soarin", "Incomum", "images/cards/art/soarin.png",
            "Wondercolt apaixonado por tortas. Ninguém voa mais rápido com fome."),
        ("c31", "Vinyl Scratch", "Rara", "images/cards/art/vinyl.png",
            "DJ Pon-3. Toca nas festas mais agitadas de Ponyville de óculos escuros."),
        ("c32", "Octavia Melody", "Rara", "images/cards/art/octavia.png",
            "Violoncelista da alta sociedade. Prefere música clássica a barulho."),
        ("c33", "Bon Bon", "Rara", "images/cards/art/bonbon.png",
            "Dos doces e das artes marciais. Tem sempre um segredo guardado."),
        ("c34", "Big Macintosh", "Rara", "images/cards/art/bigmac.png",
            "Irmão forte e calado da Applejack. Responde tudo com um 'e sim'."),
        ("c35", "Zecora", "Rara", "images/cards/art/zecora.png",
            "Zebra sábia da Floresta Everfree. Fala em rimas e faz poções."),
        ("c36", "Daring Do", "Rara", "images/cards/art/daring_do.png",
            "Aventureira e escritora. Vive as histórias que publica (quase sempre)."),
        ("c37", "Sweetie Belle", "Rara", "images/cards/art/sweetie_belle.png",
            "A voz mais doce das Cutie Mark Crusaders. Sonha em cantar no palco."),
        ("c38", "Scootaloo", "Incomum", "images/cards/art/scootaloo.png",
            "A pequena velocista das Crusaders. Ainda não voa, mas corre como o vento."),
        ("c39", "Cozy Glow", "Rara", "images/cards/art/cozy_glow.png",
            "Fofa por fora, perigosa por dentro. Adora um bom plano de dominação."),
        ("c40", "Shining Armor", "Incomum", "images/cards/art/shining_armor.png",
            "Capitão da Guarda Real e irmão da Twilight. Protege o Império de Cristal."),
        ("c41", "Flurry Heart", "Incomum", "images/cards/art/flurry_heart.png",
            "A pequena princesa alicórnio do Império de Cristal. Já nasceu com asas."),
        ("c42", "Starswirl, o Barbudo", "Incomum", "images/cards/art/starswirl.png",
            "O mago mais antigo de Equestria. Inventou feitiços que ninguém entende até hoje."),
        ("c43", "Cheese Sandwich", "Incomum", "images/cards/art/cheese_sandwich.png",
            "O pônei mais festeiro depois da Pinkie Pie. Aparece onde tem comemoração."),
        ("c44", "Lyra Heartstrings", "Rara", "images/cards/art/lyra.png",
            "Unicórnio fascinada pelo mundo dos humanos. Tem uma lira como marca."),
        ("c45", "Diamond Tiara", "Comum", "images/cards/art/diamond_tiara.png",
            "Filhinha do rico da cidade. Vive implicando com as Crusaders."),
        ("c46", "Silver Spoon", "Comum", "images/cards/art/silver_spoon.png",
            "Melhor amiga da Diamond Tiara. Tem sempre uma resposta afiada."),
        ("c47", "Gilda", "Comum", "images/cards/art/gilda.png",
            "Griffon mal-humorada de Griffonstone. No fundo, só quer uma amizade de verdade."),
    ]

    CARD_DB = {}
    for _cid, _name, _rarity, _art, _desc in CARD_DEFS:
        _info = RARITY_INFO[_rarity]
        CARD_DB[_cid] = {
            "name": _name,
            "rarity": _rarity,
            "weight": _info["weight"],
            "sell": _info["sell"],
            "art": _art,
            "desc": _desc,
        }

    CARD_IDS = list(CARD_DB.keys())

    ## --------------------------------------------------------
    ##  Sorteio de pacote (usa renpy.random)
    ## --------------------------------------------------------
    def draw_pack(size=PACK_SIZE):
        """Sorteia 'size' cartas por peso, garantindo uma Rara ou melhor."""
        weights = [CARD_DB[cid]["weight"] for cid in CARD_IDS]
        drawn = renpy.random.choices(CARD_IDS, weights=weights, k=size)
        good = any(RARITY_ORDER.index(CARD_DB[c]["rarity"]) >= 2 for c in drawn)
        if not good:
            pool = [c for c in CARD_IDS if RARITY_ORDER.index(CARD_DB[c]["rarity"]) >= 2]
            if pool:
                pw = [CARD_DB[c]["weight"] for c in pool]
                weak = [i for i, c in enumerate(drawn)
                        if RARITY_ORDER.index(CARD_DB[c]["rarity"]) < 2]
                if weak:
                    drawn[renpy.random.choice(weak)] = renpy.random.choices(pool, weights=pw, k=1)[0]
        return drawn

    ## --------------------------------------------------------
    ##  Inventário / coleção
    ## --------------------------------------------------------
    def card_count(card_id):
        return card_inventory.get(card_id, 0)

    def add_card(card_id, amount=1):
        card_inventory[card_id] = card_inventory.get(card_id, 0) + amount
        card_discovered.add(card_id)

    def sell_card(card_id):
        """Vende uma cópia repetida mantendo sempre 1 na coleção."""
        if card_inventory.get(card_id, 0) > 1:
            card_inventory[card_id] -= 1
            store.money += CARD_DB[card_id]["sell"]
            renpy.notify("Você vendeu uma cópia de %s por R$ %d." % (CARD_DB[card_id]["name"], CARD_DB[card_id]["sell"]))
            renpy.restart_interaction()
            return True
        return False

    def duplicate_value():
        total = 0
        for cid, n in card_inventory.items():
            if n > 1 and cid in CARD_DB:
                total += (n - 1) * CARD_DB[cid]["sell"]
        return total

    def sell_all_duplicates():
        total = 0
        for cid in list(card_inventory.keys()):
            n = card_inventory.get(cid, 0)
            if n > 1 and cid in CARD_DB:
                total += (n - 1) * CARD_DB[cid]["sell"]
                card_inventory[cid] = 1
        if total > 0:
            store.money += total
            renpy.notify("Você vendeu as repetidas por R$ %d." % total)
        else:
            renpy.notify("Você não tem cartas repetidas.")
        renpy.restart_interaction()

    def collection_count():
        return sum(1 for cid in CARD_IDS if card_discovered and cid in card_discovered)

    ## --------------------------------------------------------
    ##  Compra e abertura de pacote
    ## --------------------------------------------------------
    def buy_pack_and_show():
        if store.money < PACK_PRICE:
            renpy.notify("Moedas insuficientes! Você precisa de R$ %d." % PACK_PRICE)
            return
        store.money -= PACK_PRICE
        drawn = draw_pack()
        is_new = [cid not in store.card_discovered for cid in drawn]
        for cid in drawn:
            add_card(cid)
        store.current_pack = drawn
        store.current_pack_new = is_new
        store.current_pack_flipped = [False] * len(drawn)
        store.current_pack_last_flipped = -1
        store.pack_stage = "pack"
        renpy.show_screen("pack_open_screen")
        renpy.restart_interaction()

    def pack_tear():
        if store.pack_stage == "pack":
            store.pack_stage = "tearing"
            renpy.restart_interaction()

    def pack_finish_tear():
        if store.pack_stage == "tearing":
            store.pack_stage = "reveal"
            renpy.restart_interaction()

    def pack_flip_card(index):
        if store.pack_stage == "reveal" and 0 <= index < len(store.current_pack_flipped):
            if not store.current_pack_flipped[index]:
                store.current_pack_flipped[index] = True
                store.current_pack_last_flipped = index
            renpy.restart_interaction()

    def pack_all_flipped():
        return len(store.current_pack) > 0 and all(store.current_pack_flipped)

    def pack_close():
        renpy.hide_screen("pack_open_screen")
        renpy.restart_interaction()

    ## --------------------------------------------------------
    ##  Mesa de exposição (6 slots)
    ## --------------------------------------------------------
    def set_table_slot(index, card_id):
        store.table_slots[index] = card_id
        renpy.restart_interaction()

    def clear_table_slot(index):
        store.table_slots[index] = None
        renpy.restart_interaction()

    ## --------------------------------------------------------
    ##  Fichário
    ## --------------------------------------------------------
    def binder_pages():
        return max(1, (len(CARD_IDS) + BINDER_PER_PAGE - 1) // BINDER_PER_PAGE)


## ============================================================
##  Estado do jogador (default = compatível com Save/Load)
## ============================================================
default money = 100
default card_inventory = {}
default card_discovered = set()
default table_slots = [None, None, None, None, None, None]
default current_pack = []
default current_pack_flipped = []
default current_pack_new = []
default current_pack_last_flipped = -1
default pack_stage = "pack"
default binder_page = 0
default slot_editing = 0


## ============================================================
##  Animações das cartas e do pacote
## ============================================================

## Respiração do pacote fechado.
transform pack_idle:
    yoffset 0
    block:
        easein 1.1 yoffset -10
        easeout 1.1 yoffset 0
        repeat

## Carta surgindo quando o pacote é aberto.
transform pack_card_deal(delay=0.0):
    alpha 0.0 yoffset 90 zoom 0.86
    pause delay
    linear 0.24 alpha 1.0 yoffset 0 zoom 1.0

## Carta virando (flip): gira no eixo X e dá um pulinho.
transform pack_card_flip_in:
    alpha 0.0 xzoom 0.0 yzoom 0.94 yoffset 0
    parallel:
        linear 0.15 alpha 1.0 xzoom 1.08 yzoom 1.04
        linear 0.16 yoffset -16
    parallel:
        linear 0.09 xzoom 1.0 yzoom 1.0
        linear 0.16 yoffset 0

## Carta parada (sem animação de entrada).
transform pack_card_hold:
    pass

## Pacote rasgando: metade de cima voa, metade de baixo cai.
transform pack_tear_top:
    yoffset 0 rotate 0 alpha 1.0
    easeout 0.32 yoffset -150 rotate -18 alpha 0.0
transform pack_tear_bottom:
    yoffset 0 rotate 0
    easeout 0.32 yoffset 40 rotate 6

## Clarão branco no momento da rasgadura.
transform pack_flash:
    alpha 0.0
    linear 0.08 alpha 0.55
    linear 0.28 alpha 0.0

transform pack_hint_pulse:
    alpha 0.65
    linear 0.6 alpha 1.0
    linear 0.6 alpha 0.65
    repeat

## Brilho holográfico que pulsa sobre as cartas raras.
transform card_shine_anim:
    alpha 0.0
    linear 1.3 alpha 0.65
    linear 1.3 alpha 0.0
    repeat

## Estrelinhas piscando nas cartas Épica e Lendária.
transform card_sparkle(delay=0.0):
    alpha 0.0 zoom 0.25
    pause delay
    block:
        parallel:
            linear 0.32 alpha 1.0 zoom 0.55
            linear 0.5 alpha 0.0 zoom 0.22
        pause 0.55
        repeat

## Cartas da mesa balançando de leve quando é a vez delas.
transform pack_card_pulse(delay=0.0):
    yoffset 0
    pause delay
    block:
        easein 0.4 yoffset -8
        easeout 0.4 yoffset 0
        pause 2.0
        repeat


## ============================================================
##  Peças reutilizáveis de carta
## ============================================================
screen card_face(card_id, w=160, h=222, count=0, fx=True, new=False):
    $ c = CARD_DB[card_id]
    $ info = RARITY_INFO[c["rarity"]]
    $ nlen = len(c["name"])
    $ nsize = max(6, int(h * (0.060 if nlen <= 13 else (0.050 if nlen <= 19 else 0.042))))
    fixed:
        xysize (w, h)
        ## Sombra
        add Solid("#00000099") xysize (w, h) xoffset max(2, int(w * 0.025)) yoffset max(3, int(h * 0.02))
        ## Moldura da raridade
        add info["frame"] xysize (w, h)
        ## Janela central: arte do personagem
        add c["art"] fit "contain" xysize (int(w * 0.60), int(h * 0.60)) xpos int(w * 0.5) xanchor 0.5 ypos int(h * 0.47) yanchor 0.5
        ## Brilho holográfico e estrelas
        if fx and c["rarity"] in ("Rara", "Épica", "Lendária"):
            add "images/cards/new/shine.png" xysize (w, h) at card_shine_anim
            if c["rarity"] in ("Épica", "Lendária"):
                add "images/cards/new/sparkle.png" xysize (int(w * 0.17), int(w * 0.17)) xpos int(w * 0.20) ypos int(h * 0.23) at card_sparkle(0.0)
                add "images/cards/new/sparkle.png" xysize (int(w * 0.13), int(w * 0.13)) xpos int(w * 0.80) ypos int(h * 0.60) at card_sparkle(0.8)
                add "images/cards/new/sparkle.png" xysize (int(w * 0.10), int(w * 0.10)) xpos int(w * 0.30) ypos int(h * 0.70) at card_sparkle(1.6)
        ## Selo de raridade
        add info["badge"] xysize (int(w * 0.20), int(w * 0.20)) xpos int(w * 0.868) xanchor 0.5 ypos int(h * 0.098) yanchor 0.5
        text info["code"] size max(7, int(h * 0.052)) color "#ffffff" outlines [(max(1, int(h * 0.01)), "#00000099", 0, 0)] xpos int(w * 0.868) xanchor 0.5 ypos int(h * 0.098) yanchor 0.5
        ## Nome na fita
        text c["name"] size nsize color "#5a2440" xpos int(w * 0.5) xanchor 0.5 ypos int(h * 0.868) yanchor 0.5 xsize int(w * 0.58) text_align 0.5
        ## Número da carta
        text ("Nº " + card_id[1:]) size max(5, int(h * 0.030)) color "#8a6a45" xpos int(w * 0.5) xanchor 0.5 ypos int(h * 0.918) yanchor 0.5
        if count > 0:
            frame:
                xalign 1.0 yalign 0.0
                offset (-1, 3)
                background Solid("#120f1ae6")
                padding (max(3, int(w * 0.03)), 1)
                text ("x" + str(count)) size max(8, int(h * 0.05)) color "#ffd166"
        if new:
            frame:
                xalign 0.0 yalign 0.0
                offset (1, 3)
                background Solid("#ff5fa2ee")
                padding (max(3, int(w * 0.03)), 1)
                text "NOVO" size max(7, int(h * 0.04)) color "#ffffff"

## Verso da carta.
screen card_back(w=160, h=222):
    fixed:
        xysize (w, h)
        add Solid("#00000099") xysize (w, h) xoffset max(2, int(w * 0.025)) yoffset max(3, int(h * 0.02))
        add "images/cards/new/back.png" xysize (w, h)

## Carta ainda não descoberta (silhueta escura) ou slot vazio.
screen card_silhouette(w=160, h=222, symbol="?"):
    fixed:
        xysize (w, h)
        add Solid("#171221") xysize (w, h)
        add "images/cards/new/back.png" xysize (w, h) alpha 0.16
        text symbol size max(22, int(h * 0.2)) color "#5a4f75" align (0.5, 0.5)


## ============================================================
##  Mesa de Cartas (tela principal do módulo)
## ============================================================
screen card_table_screen():
    modal True
    fixed:
        at custom_zoom
        xysize (1280, 720)
        style_prefix "custom"
        add "images/bg_mesa_cartas.png"
        add Solid("#00000055")

        ## Topo esquerdo: título e coleção
        frame:
            align (0.0, 0.0)
            offset (18, 14)
            background Solid("#1a1428d8")
            padding (16, 8)
            vbox:
                spacing 2
                text "Mesa de Cartas" size 26 color "#ffe9f5"
                text ("Coleção: %d / %d" % (collection_count(), len(CARD_IDS))) size 13 color "#cbbddb"

        ## Topo direito: dinheiro
        frame:
            align (1.0, 0.0)
            offset (-18, 14)
            background Solid("#1a1428d8")
            padding (14, 8)
            text "R$ [money]" size 20 color "#ffd166"

        ## Navegação
        vbox:
            align (1.0, 0.0)
            offset (-18, 66)
            spacing 8
            textbutton "Fichário" action Show("binder_screen") background Solid("#3a2a5aee") hover_background Solid("#5a3f8aee") padding (14, 6) text_color "#fff0fa" text_hover_color "#ffffff"
            textbutton "Voltar ao Quarto" action Function(close_place, "card_table_screen", tr_minigame) background Solid("#2a2238ee") hover_background Solid("#44365cee") padding (14, 6) text_color "#e8ddf5" text_hover_color "#ffffff"

        ## 6 slots de exposição
        vbox:
            align (0.5, 0.43)
            spacing 8
            frame:
                xalign 0.5
                background Solid("#1a1428b8")
                padding (14, 4)
                text "Mesa de Exposição" size 15 color "#e8ddf5"
            hbox:
                spacing 12
                xalign 0.5
                for i in range(6):
                    button:
                        action [SetVariable("slot_editing", i), Show("slot_picker_screen")]
                        hover_background Frame("hotspot_glow", 38, 38)
                        if table_slots[i]:
                            use card_face(table_slots[i], 136, 189)
                        else:
                            use card_silhouette(136, 189, "+")

        ## Bancada de pacotes
        frame:
            align (0.5, 1.0)
            offset (0, -14)
            background Solid("#1a1428e8")
            padding (18, 10)
            hbox:
                spacing 16
                yalign 0.5
                add "images/cards/new/pack.png" zoom 0.13 yalign 0.5 at pack_idle
                vbox:
                    spacing 3
                    yalign 0.5
                    text "Bancada de Pacotes" size 19 color "#ffe9f5"
                    text "Pacote de [PACK_SIZE] cartas - R$ [PACK_PRICE]" size 13 color "#cbbddb"
                    text "Sempre vem pelo menos uma Rara ou melhor!" size 12 color "#ffb1d4"
                textbutton "Comprar Pacote" action Function(buy_pack_and_show) background Solid("#ff6fa8") hover_background Solid("#ff93c0") padding (22, 12) text_color "#3a0f27" text_hover_color "#2a081b" text_size 20 yalign 0.5


## ============================================================
##  Abertura do pacote: rasgar e virar as cartas
## ============================================================
screen pack_open_screen():
    modal True
    fixed:
        at custom_zoom
        xysize (1280, 720)
        style_prefix "custom"
        add "images/bg_mesa_cartas.png"
        add Solid("#0d0a14e0")

        ## Título
        frame:
            align (0.5, 0.0)
            offset (0, 16)
            background Solid("#1a1428d8")
            padding (20, 8)
            if pack_stage == "pack":
                text "Pacote de [PACK_SIZE] cartas" size 24 color "#ffe9f5"
            elif pack_stage == "tearing":
                text "Rasgando o pacote..." size 24 color "#ffe9f5"
            elif pack_all_flipped():
                text "Pacote aberto!" size 24 color "#ffe9f5"
            else:
                text "Clique nas cartas para virar" size 24 color "#ffe9f5"

        ## --- Fase 1: pacote fechado ---
        if pack_stage == "pack":
            add "images/cards/new/pack.png" at pack_idle xpos 640 xanchor 0.5 ypos 128 zoom 0.50
            button:
                xpos 520 ypos 128 xysize (240, 430)
                background None
                hover_background Frame("hotspot_glow", 38, 38)
                action Function(pack_tear)
            text "Clique para rasgar o pacote!" size 22 color "#ffe9f5" xalign 0.5 ypos 628 at pack_hint_pulse

        ## --- Fase 2: rasgando ---
        elif pack_stage == "tearing":
            add "images/cards/new/pack_bottom.png" at pack_tear_bottom xpos 640 xanchor 0.5 ypos 128 zoom 0.50
            add "images/cards/new/pack_top.png" at pack_tear_top xpos 640 xanchor 0.5 ypos 128 zoom 0.50
            add Solid("#ffffff") at pack_flash
            timer 0.55 action Function(pack_finish_tear)

        ## --- Fase 3: cartas para virar ---
        elif pack_stage == "reveal":
            $ n_cards = len(current_pack)
            $ cw = 176
            $ ch = 244
            $ gap = 22
            $ total_w = n_cards * cw + (n_cards - 1) * gap
            $ start_x = 640 - total_w // 2
            $ cy = 200
            for i, cid in enumerate(current_pack):
                $ cx = start_x + i * (cw + gap)
                $ card_info = RARITY_INFO[CARD_DB[cid]["rarity"]]
                $ flipped = i < len(current_pack_flipped) and current_pack_flipped[i]
                $ is_new = i < len(current_pack_new) and current_pack_new[i]
                fixed:
                    xpos cx ypos cy xysize (cw, ch)
                    if flipped:
                        ## Halo de raridade atrás da carta
                        if CARD_DB[cid]["rarity"] in ("Épica", "Lendária"):
                            add Transform("images/cards/new/glow.png", matrixcolor=TintMatrix(card_info["color"])) xysize (cw + 60, ch + 60) xpos -30 ypos -30 at card_glow
                        if i == current_pack_last_flipped:
                            fixed:
                                at pack_card_flip_in
                                xysize (cw, ch)
                                use card_face(cid, cw, ch, 0, True, is_new)
                        else:
                            use card_face(cid, cw, ch, 0, True, is_new)
                    else:
                        button:
                            at (pack_card_deal(0.07 * i) if current_pack_last_flipped < 0 else pack_card_hold)
                            xysize (cw, ch)
                            background None
                            hover_background Frame("hotspot_glow", 38, 38)
                            action Function(pack_flip_card, i)
                            use card_back(cw, ch)

            ## Botões finais
            if pack_all_flipped():
                hbox:
                    xalign 0.5 ypos 598
                    spacing 22
                    textbutton "Continuar" action Function(pack_close) background Solid("#ff6fa8") hover_background Solid("#ff93c0") padding (26, 10) text_color "#3a0f27" text_hover_color "#2a081b" text_size 22
                    if money >= PACK_PRICE:
                        textbutton "Abrir outro pacote (R$ [PACK_PRICE])" action Function(buy_pack_and_show) background Solid("#4aa3ff") hover_background Solid("#79bcff") padding (22, 10) text_color "#0d2a4d" text_hover_color "#06182e" text_size 20
                text ("Você tem R$ %d" % money) size 15 color "#cbbddb" xalign 0.5 ypos 664
            else:
                $ rest = sum(1 for f in current_pack_flipped if not f)
                text ("Faltam %d carta(s) para virar" % rest) size 15 color "#cbbddb" xalign 0.5 ypos 658


transform card_glow:
    alpha 0.5
    linear 0.6 alpha 1.0
    linear 0.6 alpha 0.5
    repeat


## ============================================================
##  Fichário / Álbum (grade 3x2 por página)
## ============================================================
screen binder_screen():
    modal True
    fixed:
        at custom_zoom
        xysize (1280, 720)
        style_prefix "custom"
        add "images/bg_mesa_cartas.png"
        add Solid("#120f1ad8")

        $ total_pages = binder_pages()
        $ first = binder_page * BINDER_PER_PAGE
        $ page_ids = CARD_IDS[first:first + BINDER_PER_PAGE]
        $ dup_value = duplicate_value()

        frame:
            align (0.0, 0.0)
            offset (18, 14)
            background Solid("#1a1428d8")
            padding (16, 8)
            vbox:
                spacing 2
                text "Fichário" size 26 color "#ffe9f5"
                text ("Coleção: %d / %d  •  Página %d / %d" % (collection_count(), len(CARD_IDS), binder_page + 1, total_pages)) size 13 color "#cbbddb"

        frame:
            align (1.0, 0.0)
            offset (-18, 14)
            background Solid("#1a1428d8")
            padding (14, 8)
            text "R$ [money]" size 20 color "#ffd166"

        grid 3 2:
            align (0.5, 0.55)
            spacing 16
            xspacing 34
            for i in range(BINDER_PER_PAGE):
                if i < len(page_ids):
                    $ cid = page_ids[i]
                    $ cdb = CARD_DB[cid]
                    $ rar = RARITY_INFO[cdb["rarity"]]
                    vbox:
                        spacing 3
                        xalign 0.5
                        if cid in card_discovered:
                            use card_face(cid, 150, 208, card_inventory.get(cid, 0))
                            hbox:
                                xalign 0.5
                                spacing 8
                                text cdb["rarity"] size 11 color rar["light"] yalign 0.5
                                if card_inventory.get(cid, 0) > 1:
                                    textbutton ("Vender R$ " + str(cdb["sell"])) action Function(sell_card, cid) background Solid("#3a2a5aee") hover_background Solid("#5a3f8aee") padding (8, 2) text_size 11 text_color "#ffd166" text_hover_color "#ffffff" yalign 0.5
                        else:
                            use card_silhouette(150, 208)
                            text "???" size 12 color "#5a4f75" xalign 0.5

        hbox:
            align (0.5, 1.0)
            offset (0, -14)
            spacing 16
            textbutton "< Anterior" action SetVariable("binder_page", max(0, binder_page - 1)) background Solid("#2a2238ee") hover_background Solid("#44365cee") padding (14, 6) text_color "#e8ddf5" text_hover_color "#ffffff"
            textbutton "Fechar" action Hide("binder_screen") background Solid("#ff6fa8") hover_background Solid("#ff93c0") padding (20, 6) text_color "#3a0f27" text_hover_color "#2a081b"
            textbutton "Próxima >" action SetVariable("binder_page", min(total_pages - 1, binder_page + 1)) background Solid("#2a2238ee") hover_background Solid("#44365cee") padding (14, 6) text_color "#e8ddf5" text_hover_color "#ffffff"
            if dup_value > 0:
                textbutton ("Vender repetidas (R$ " + str(dup_value) + ")") action Function(sell_all_duplicates) background Solid("#3a2a5aee") hover_background Solid("#5a3f8aee") padding (14, 6) text_size 13 text_color "#ffd166" text_hover_color "#ffffff"


## ============================================================
##  Seletor de carta para um slot da mesa
## ============================================================
screen slot_picker_screen():
    modal True
    fixed:
        at custom_zoom
        xysize (1280, 720)
        style_prefix "custom"
        add "images/bg_mesa_cartas.png"
        add Solid("#0d0a14dc")

        text ("Escolher carta para o slot " + str(slot_editing + 1)) size 24 color "#ffe9f5" xalign 0.5 ypos 18

        if not any(card_count(cid) > 0 for cid in CARD_IDS):
            text "Você ainda não tem cartas. Compre um pacote na mesa!" size 18 color "#9d8fb8" align (0.5, 0.45)
        else:
            vpgrid:
                cols 5
                spacing 12
                xspacing 18
                align (0.5, 0.52)
                xsize 1040
                ysize 480
                scrollbars "vertical"
                mousewheel True
                for cid in CARD_IDS:
                    if card_count(cid) > 0:
                        button:
                            action [Function(set_table_slot, slot_editing, cid), Hide("slot_picker_screen")]
                            hover_background Frame("hotspot_glow", 38, 38)
                            use card_face(cid, 150, 208, card_count(cid))

        hbox:
            align (0.5, 1.0)
            offset (0, -14)
            spacing 26
            if table_slots[slot_editing]:
                textbutton "Remover carta do slot" action [Function(clear_table_slot, slot_editing), Hide("slot_picker_screen")] background Solid("#3a2a5aee") hover_background Solid("#5a3f8aee") padding (14, 6)
            textbutton "Cancelar" action Hide("slot_picker_screen") background Solid("#2a2238ee") hover_background Solid("#44365cee") padding (14, 6)
