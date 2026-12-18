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
        "Comum":    {"color": "#8899a6"},
        "Rara":     {"color": "#4aa3ff"},
        "Épica":    {"color": "#b46aff"},
        "Lendária": {"color": "#ffcc44"},
    }

    ## --------------------------------------------------------
    ##  Banco de dados das cartas
    ##    weight -> peso de drop (quanto maior, mais comum)
    ##    sell   -> valor de venda de uma cópia repetida
    ## --------------------------------------------------------
    CARD_DB = {
        "c01": {
            "name": "Parafuso Enferrujado",
            "rarity": "Comum",
            "weight": 100,
            "sell": 3,
            "desc": "Um parafuso solto embaixo da cama. Nenhum móvel do quarto usa esse tipo.",
        },
        "c02": {
            "name": "Fita Cassete",
            "rarity": "Comum",
            "weight": 100,
            "sell": 3,
            "desc": "Etiqueta escrita à mão: 'não escute depois da meia-noite'.",
        },
        "c03": {
            "name": "Olho de Vidro",
            "rarity": "Comum",
            "weight": 100,
            "sell": 4,
            "desc": "Ainda pisca quando ninguém está olhando.",
        },
        "c04": {
            "name": "Chave do Quarto",
            "rarity": "Comum",
            "weight": 100,
            "sell": 4,
            "desc": "Abre a porta... só pelo lado de fora.",
        },
        "c05": {
            "name": "Pétala Seca",
            "rarity": "Comum",
            "weight": 100,
            "sell": 2,
            "desc": "Pétala de plástico. Cheira a óleo queimado.",
        },
        "c06": {
            "name": "Borboleta de Metal",
            "rarity": "Rara",
            "weight": 40,
            "sell": 12,
            "desc": "As asas batem um segundo depois do som.",
        },
        "c07": {
            "name": "Sorriso Rachado",
            "rarity": "Rara",
            "weight": 40,
            "sell": 14,
            "desc": "Um sorriso pintado que continua largo demais quando você desvia o olhar.",
        },
        "c08": {
            "name": "Coração de Relógio",
            "rarity": "Rara",
            "weight": 40,
            "sell": 12,
            "desc": "Tique-taque. Às vezes ele pula um batimento de propósito.",
        },
        "c09": {
            "name": "Garota de Porcelana",
            "rarity": "Épica",
            "weight": 12,
            "sell": 40,
            "desc": "Selada em uma caixa de vidro. A plaquinha diz: 'ela ainda não está pronta'.",
        },
        "c10": {
            "name": "Lágrima de Óleo",
            "rarity": "Épica",
            "weight": 12,
            "sell": 45,
            "desc": "Uma gota negra que nunca seca. Faz o chão lembrar de fome.",
        },
        "c11": {
            "name": "Noiva do Robô",
            "rarity": "Lendária",
            "weight": 3,
            "sell": 150,
            "desc": "Véu de fios. Aliança de aço. Ela espera no quarto do fundo.",
        },
        "c12": {
            "name": "Última Mensagem",
            "rarity": "Lendária",
            "weight": 3,
            "sell": 200,
            "desc": "Uma carta que se escreve sozinha, sempre com a mesma frase: 'volte para mim'.",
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

## Frente da carta (placeholder colorido pela raridade).
screen card_face(card_id, w=160, h=230, count=0):
    style_prefix "custom"
    $ c = CARD_DB[card_id]
    $ col = RARITY_INFO[c["rarity"]]["color"]
    frame:
        xysize (w, h)
        background Solid(col)
        padding (3, 3)
        frame:
            background Solid("#201a2b")
            padding (6, 6)
            vbox:
                spacing 4
                add Solid(col) xysize (w - 24, h - 130)
                text (c["name"]) size 12 color "#ffffff" xsize (w - 24)
                text (c["rarity"]) size 10 color col
                if count > 0:
                    text ("x" + str(count)) size 11 color "#ffd166" xalign 1.0

## Verso da carta (pacote fechado).
screen card_back(w=160, h=230):
    style_prefix "custom"
    frame:
        xysize (w, h)
        background Solid("#4b3a6b")
        padding (3, 3)
        frame:
            background Solid("#241c33")
            text "?" size 48 color "#8a76b8" align (0.5, 0.5)

## Carta ainda não descoberta (silhueta escura).
screen card_silhouette(w=160, h=230):
    style_prefix "custom"
    frame:
        xysize (w, h)
        background Solid("#2a2435")
        padding (3, 3)
        frame:
            background Solid("#1b1622")
            text "?" size 48 color "#3d3550" align (0.5, 0.5)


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
        add Solid("#120f1a")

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
            textbutton "Voltar ao Quarto" action Hide("card_table_screen")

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
                            use card_face(table_slots[i], 120, 170)
                        else:
                            frame:
                                xysize (120, 170)
                                background Solid("#1d1727")
                                text "+" size 36 color "#3d3550" align (0.5, 0.5)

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
                if unopened_packs > 0:
                    textbutton ("Abrir pacote guardado (" + str(unopened_packs) + ")") action Function(open_pending_pack)


## ============================================================
##  Revelação do pacote (cartas viradas para baixo)
## ============================================================
screen pack_reveal_screen():
    modal True
    fixed:
        at custom_zoom
        xysize (1280, 720)
        style_prefix "custom"
        add Solid("#0d0a14")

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
        add Solid("#120f1a")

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
                            use card_face(cid, 150, 210, card_inventory.get(cid, 0))
                            if card_inventory.get(cid, 0) > 1:
                                $ preco = CARD_DB[cid]["sell"]
                                textbutton ("Vender (R$ " + str(preco) + ")") action Function(sell_card, cid) text_size 14 xalign 0.5
                            else:
                                text "única" size 12 color "#5a4f75" xalign 0.5
                        else:
                            use card_silhouette(150, 210)
                            text "???" size 12 color "#5a4f75" xalign 0.5
                    else:
                        frame:
                            xysize (150, 210)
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
        add Solid("#0d0a14")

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
