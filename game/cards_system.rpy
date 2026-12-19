## ============================================================
##  cards_system.rpy
##  Mesa de Cartas e Fichário - primeiro módulo do projeto.
##
##  Como chamar:
##    - da história:   call screen card_table_screen
##    - do quarto:     Show("card_table_screen")
##
##  Autossuficiente: usa só placeholders (Solid/Frame/Text),
##  nenhuma imagem é necessária.
## ============================================================


init python:

    ## --------------------------------------------------------
    ##  Configuração geral
    ## --------------------------------------------------------
    PACK_PRICE = 50
    PACK_SIZE = 3
    BINDER_PER_PAGE = 6

    RARITY_INFO = {
        "Comum":    {"color": "#8899a6", "ink": "#566573", "frame": "images/cards/frame_common.png"},
        "Rara":     {"color": "#4aa3ff", "ink": "#2b6cb0", "frame": "images/cards/frame_rare.png"},
        "Épica":    {"color": "#b46aff", "ink": "#7a3fc0", "frame": "images/cards/frame_epic.png"},
        "Lendária": {"color": "#ffcc44", "ink": "#a87400", "frame": "images/cards/frame_legendary.png"},
    }

    ## --------------------------------------------------------
    ##  Banco de dados das cartas
    ##    weight -> peso de drop (quanto maior, mais comum)
    ##    sell   -> valor de venda de uma cópia repetida
    ##    art    -> arte da carta (pacote My Little Pony)
    ## --------------------------------------------------------
    CARD_DB = {
        "c01": {
            "name": "Twilight Sparkle",
            "rarity": "Épica",
            "weight": 12,
            "sell": 40,
            "art": "images/cards/pony_twilight.png",
            "desc": "A pônei mais estudiosa de Ponyville. Sabe tudo sobre magia, menos como relaxar.",
        },
        "c02": {
            "name": "Rainbow Dash",
            "rarity": "Rara",
            "weight": 40,
            "sell": 12,
            "art": "images/cards/pony_rainbow.png",
            "desc": "Rápida, barulhenta e dona da nuvem mais estilosa do céu.",
        },
        "c03": {
            "name": "Pinkie Pie",
            "rarity": "Rara",
            "weight": 40,
            "sell": 12,
            "art": "images/cards/pony_pinkie.png",
            "desc": "Se você ouvir uma festa, provavelmente é ela. Se não ouvir, também é ela.",
        },
        "c04": {
            "name": "Fluttershy",
            "rarity": "Rara",
            "weight": 40,
            "sell": 12,
            "art": "images/cards/pony_fluttershy.png",
            "desc": "Fala baixinho e cuida de todo bicho que encontra. Cuidado com a cara de brava.",
        },
        "c05": {
            "name": "Rarity",
            "rarity": "Rara",
            "weight": 40,
            "sell": 12,
            "art": "images/cards/pony_rarity.png",
            "desc": "Costureira da alta sociedade. O vestido mais bonito é sempre o próximo.",
        },
        "c06": {
            "name": "Applejack",
            "rarity": "Épica",
            "weight": 12,
            "sell": 40,
            "art": "images/cards/pony_applejack.png",
            "desc": "Dona da fazenda Apple. Honesta até demais e forte como um trator.",
        },
        "c07": {
            "name": "As Mane 6",
            "rarity": "Lendária",
            "weight": 3,
            "sell": 150,
            "art": "images/cards/pony_mane6.png",
            "desc": "As seis amigas juntas. A amizade é literalmente a magia que salva Equestria.",
        },
        "c08": {
            "name": "Twilight (Garota)",
            "rarity": "Comum",
            "weight": 100,
            "sell": 3,
            "art": "images/cards/pony_twilight_eg.png",
            "desc": "Twilight com duas pernas e um cabelo que desafia a gravidade.",
        },
        "c09": {
            "name": "Rainbow (Garota)",
            "rarity": "Comum",
            "weight": 100,
            "sell": 3,
            "art": "images/cards/pony_rainbow_eg.png",
            "desc": "Rainbow no mundo humano. Ainda aposta corrida com todo mundo.",
        },
        "c10": {
            "name": "Applejack (Garota)",
            "rarity": "Comum",
            "weight": 100,
            "sell": 3,
            "art": "images/cards/pony_applejack_eg.png",
            "desc": "Cowgirl de chapéu e botas. Trabalha na lanchonete e nunca reclama do café.",
        },
        "c11": {
            "name": "Apple Bloom",
            "rarity": "Comum",
            "weight": 100,
            "sell": 3,
            "art": "images/cards/pony_applebloom_eg.png",
            "desc": "A caçula da família Apple, sempre inventando moda com as amigas.",
        },
        "c12": {
            "name": "Rarity (Garota)",
            "rarity": "Comum",
            "weight": 100,
            "sell": 3,
            "art": "images/cards/pony_rarity_eg.png",
            "desc": "Estilista de olho roxo e óculos de armação. Nada de mau gosto por perto.",
        },
    }

    CARD_IDS = list(CARD_DB.keys())

    ## --------------------------------------------------------
    ##  Sorteio de pacote (usa renpy.random)
    ## --------------------------------------------------------
    def draw_pack(size=PACK_SIZE):
        """Sorteia 'size' cartas por peso e retorna uma lista de IDs."""
        weights = [CARD_DB[cid]["weight"] for cid in CARD_IDS]
        return renpy.random.choices(CARD_IDS, weights=weights, k=size)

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
            renpy.restart_interaction()
            return True
        return False

    ## --------------------------------------------------------
    ##  Compra e abertura de pacote
    ## --------------------------------------------------------
    def buy_pack_and_show():
        if store.money < PACK_PRICE:
            renpy.notify("Moedas insuficientes!")
            return
        store.money -= PACK_PRICE
        drawn = draw_pack()
        store.current_pack = drawn
        store.current_pack_flipped = [False] * len(drawn)
        for cid in drawn:
            add_card(cid)
        renpy.show_screen("pack_reveal_screen")
        renpy.restart_interaction()

    def flip_pack_card(index):
        if 0 <= index < len(store.current_pack_flipped):
            store.current_pack_flipped[index] = True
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
default binder_page = 0
default slot_editing = 0


## ============================================================
##  Peças reutilizáveis de carta
## ============================================================

## Frente da carta: moldura da raridade + janela de arte + nome e raridade.
screen card_face(card_id, w=160, h=230, count=0):
    style_prefix "custom"
    $ c = CARD_DB[card_id]
    $ info = RARITY_INFO[c["rarity"]]
    $ col = info["color"]
    $ ink = info["ink"]
    $ rsize = max(8, int(h * 0.045))
    $ nsize = max(9, int(h * 0.052))
    fixed:
        xysize (w, h)
        ## Sombra para dar profundidade
        add Solid("#00000066") xysize (w, h) xoffset max(2, int(w * 0.02)) yoffset max(3, int(h * 0.018))
        ## Base escura da carta
        add Solid("#1b1428") xysize (w, h)
        ## Janela da arte (fundo escuro + brilho da raridade)
        add Solid("#0f0a18") xysize (int(w * 0.78), int(h * 0.65)) xpos 0.5 xanchor 0.5 ypos 0.4625 yanchor 0.5
        add Solid(col + "33") xysize (int(w * 0.74), int(h * 0.61)) xpos 0.5 xanchor 0.5 ypos 0.4625 yanchor 0.5
        ## Arte da pônei
        add c["art"] fit "contain" xysize (int(w * 0.70), int(h * 0.58)) xpos 0.5 xanchor 0.5 ypos 0.4625 yanchor 0.5
        ## Moldura
        add info["frame"] fit "contain" xysize (w, h)
        ## Raridade no topo
        text c["rarity"] size rsize color ink xpos 0.5 xanchor 0.5 ypos 0.094 yanchor 0.5 xsize int(w * 0.56) text_align 0.5
        ## Nome na base
        text c["name"] size nsize color "#3a2b4d" xpos 0.5 xanchor 0.5 ypos 0.865 yanchor 0.5 xsize int(w * 0.72) text_align 0.5
        if count > 0:
            frame:
                xalign 1.0 yalign 0.0
                offset (-2, 4)
                background Solid("#120f1ae6")
                padding (max(3, int(w * 0.03)), 1)
                text ("x" + str(count)) size max(9, int(h * 0.05)) color "#ffd166"

## Verso da carta (pacote fechado).
screen card_back(w=160, h=230):
    style_prefix "custom"
    fixed:
        xysize (w, h)
        add "images/cards/card_back.png" fit "contain" xysize (w, h)

## Carta ainda não descoberta (silhueta escura) ou slot vazio.
screen card_silhouette(w=160, h=230, symbol="?"):
    style_prefix "custom"
    fixed:
        xysize (w, h)
        add Solid("#171221")
        add "images/cards/card_back.png" fit "contain" xysize (w, h) alpha 0.18
        text symbol size max(22, int(h * 0.2)) color "#5a4f75" align (0.5, 0.5)


## ============================================================
##  Mesa de Cartas (tela principal do módulo)
##  O Hub do quarto fica em hub_system.rpy (screen hub_screen).
## ============================================================
screen card_table_screen():
    modal True
    fixed:
        at custom_zoom
        xysize (1280, 720)
        style_prefix "custom"
        add "images/bg_mesa_cartas.png"
        add Solid("#00000066")

        ## HUD
        frame:
            align (1.0, 0.0)
            offset (-20, 16)
            background Solid("#241c33")
            padding (14, 8)
            text "R$ [money]" size 20 color "#ffd166"

        text "Mesa de Cartas" size 30 color "#cbbddb" align (0.0, 0.0) offset (24, 18)

        ## Navegação
        vbox:
            align (1.0, 0.0)
            offset (-20, 70)
            spacing 10
            textbutton "Fichário" action Show("binder_screen")
            textbutton "Voltar ao Quarto" action Function(close_place, "card_table_screen", tr_minigame)

        ## 6 slots de exposição
        vbox:
            align (0.5, 0.42)
            spacing 14
            text "Mesa de Exposição (6 slots)" size 18 color "#9d8fb8" xalign 0.5
            hbox:
                spacing 14
                for i in range(6):
                    button:
                        action [SetVariable("slot_editing", i), Show("slot_picker_screen")]
                        if table_slots[i]:
                            use card_face(table_slots[i], 140, 196)
                        else:
                            use card_silhouette(140, 196, "+")

        ## Bancada de pacotes
        frame:
            align (0.5, 1.0)
            offset (0, -20)
            background Solid("#241c33")
            padding (20, 14)
            hbox:
                spacing 20
                vbox:
                    spacing 4
                    text "Bancada de Pacotes" size 18 color "#cbbddb"
                    text "Pacote de [PACK_SIZE] cartas - R$ [PACK_PRICE]" size 14 color "#9d8fb8"
                textbutton "Comprar Pacote" action Function(buy_pack_and_show)


## ============================================================
##  Revelação do pacote (cartas viradas para baixo)
## ============================================================
screen pack_reveal_screen():
    modal True
    fixed:
        at custom_zoom
        xysize (1280, 720)
        style_prefix "custom"
        add "images/bg_mesa_cartas.png"
        add Solid("#0d0a14dd")

        text "Pacote aberto!" size 30 color "#cbbddb" align (0.5, 0.08)

        hbox:
            align (0.5, 0.5)
            spacing 40
            for i, cid in enumerate(current_pack):
                if i < len(current_pack_flipped) and current_pack_flipped[i]:
                    use card_face(cid, 200, 290)
                else:
                    button:
                        action Function(flip_pack_card, i)
                        use card_back(200, 290)

        if all(current_pack_flipped):
            textbutton "Continuar" action Hide("pack_reveal_screen") align (0.5, 0.9)
        else:
            text "Clique nas cartas para virá-las" size 16 color "#9d8fb8" align (0.5, 0.9)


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
        add Solid("#120f1acc")

        $ total_pages = binder_pages()
        $ first = binder_page * BINDER_PER_PAGE
        $ page_ids = CARD_IDS[first:first + BINDER_PER_PAGE]

        text "Fichário" size 30 color "#cbbddb" align (0.0, 0.0) offset (24, 18)
        text ("Página " + str(binder_page + 1) + " / " + str(total_pages)) size 16 color "#9d8fb8" align (0.5, 0.0) offset (0, 30)

        grid 3 2:
            align (0.5, 0.5)
            spacing 18
            for i in range(BINDER_PER_PAGE):
                vbox:
                    spacing 4
                    if i < len(page_ids):
                        $ cid = page_ids[i]
                        if cid in card_discovered:
                            use card_face(cid, 160, 224, card_inventory.get(cid, 0))
                            if card_inventory.get(cid, 0) > 1:
                                $ preco = CARD_DB[cid]["sell"]
                                textbutton ("Vender (R$ " + str(preco) + ")") action Function(sell_card, cid) text_size 14 xalign 0.5
                            else:
                                text "única" size 12 color "#5a4f75" xalign 0.5
                        else:
                            use card_silhouette(160, 224)
                            text "???" size 12 color "#5a4f75" xalign 0.5
                    else:
                        frame:
                            xysize (160, 224)
                            background Solid("#171221")

        hbox:
            align (0.5, 1.0)
            offset (0, -20)
            spacing 30
            textbutton "< Anterior" action SetVariable("binder_page", max(0, binder_page - 1))
            textbutton "Fechar" action Hide("binder_screen")
            textbutton "Próxima >" action SetVariable("binder_page", min(total_pages - 1, binder_page + 1))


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
        add Solid("#0d0a14cc")

        text ("Escolher carta para o slot " + str(slot_editing + 1)) size 26 color "#cbbddb" align (0.5, 0.05)

        if not any(card_count(cid) > 0 for cid in CARD_IDS):
            text "Você ainda não tem cartas. Compre um pacote na mesa!" size 18 color "#9d8fb8" align (0.5, 0.45)
        else:
            vpgrid:
                cols 5
                spacing 14
                align (0.5, 0.52)
                xsize 1000
                ysize 480
                scrollbars "vertical"
                mousewheel True
                for cid in CARD_IDS:
                    if card_count(cid) > 0:
                        button:
                            action [Function(set_table_slot, slot_editing, cid), Hide("slot_picker_screen")]
                            use card_face(cid, 150, 210, card_count(cid))

        hbox:
            align (0.5, 1.0)
            offset (0, -20)
            spacing 30
            if table_slots[slot_editing]:
                textbutton "Remover carta do slot" action [Function(clear_table_slot, slot_editing), Hide("slot_picker_screen")]
            textbutton "Cancelar" action Hide("slot_picker_screen")
