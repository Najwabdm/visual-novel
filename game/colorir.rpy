## ============================================================
##  colorir.rpy
##  Minigame de colorir: escolha uma cor e clique nas áreas
##  do desenho para pintar. As páginas e as máscaras das áreas
##  ficam em images/colorir/ e são geradas por script.
##
##  Como chamar:
##    - da história:   call colorir
##    - de uma tela:   action CallInNewContext("colorir")
## ============================================================


init python:

    COLORIR_PALETTE = [
        ("#ff8fb8", "Rosa"),
        ("#ff5a7a", "Vermelho"),
        ("#ff9a4d", "Laranja"),
        ("#ffd84d", "Amarelo"),
        ("#b8e05f", "Limão"),
        ("#57c96b", "Verde"),
        ("#3fd0c4", "Turquesa"),
        ("#5fc3ff", "Céu"),
        ("#5a7dff", "Azul"),
        ("#a06aff", "Roxo"),
        ("#d4a6ff", "Lilás"),
        ("#c08a5a", "Marrom"),
        ("#ffd9b8", "Pele"),
        ("#f2f2f2", "Branco"),
        ("#7a7a8c", "Cinza"),
    ]

    COLORIR_PAGE_SIZE = 560

    def colorir_fill(page_id, region_idx):
        page = store.colorir_state.setdefault(page_id, {})
        page[region_idx] = store.colorir_color
        renpy.restart_interaction()

    def colorir_clear_page(page_id):
        store.colorir_state[page_id] = {}
        renpy.restart_interaction()

    def colorir_finish(page_id, total):
        page = store.colorir_state.get(page_id, {})
        if total > 0 and len(page) * 3 >= total:
            if page_id not in store.colorir_done_pages:
                store.colorir_done_pages.add(page_id)
                store.stress = max(0, store.stress - 5)
                renpy.notify("Que lindo! O desenho foi para a parede do quarto. Estresse -5.")
            else:
                renpy.notify("Ficou uma graça!")
        else:
            renpy.notify("Pinte mais um pouco antes de concluir.")
        renpy.restart_interaction()

    def colorir_page_done(page_id):
        return page_id in store.colorir_done_pages


default colorir_state = {}
default colorir_page = 0
default colorir_color = "#ff8fb8"
default colorir_done_pages = set()


## ============================================================
##  Tela do minigame de colorir
## ============================================================
screen colorir_screen():
    modal True
    fixed:
        at custom_zoom
        xysize (1280, 720)
        style_prefix "custom"

        add Solid("#1d1830")
        add Solid("#2a2142") xysize (1280, 56)

        $ total_pages = len(COLOR_PAGES)
        $ pi = max(0, min(total_pages - 1, colorir_page))
        $ page = COLOR_PAGES[pi] if total_pages > 0 else None

        ## Título
        text "Colorir" size 26 color "#ffe9f5" xpos 26 ypos 13
        text "Escolha uma cor e clique nas partes do desenho" size 13 color "#c8b6dd" xpos 126 ypos 24

        textbutton "Sair" action Return() align (1.0, 0.0) offset (-24, 10) background Solid("#3a2a5a") hover_background Solid("#5a3f8a") padding (18, 8) text_color "#ffe9f5" text_hover_color "#ffffff"

        if page is None:
            text "Nenhum desenho disponível." size 22 color "#cbbddb" align (0.5, 0.5)
        else:
            $ pid = page["id"]
            $ fills = colorir_state.get(pid, {})

            ## Abas dos desenhos
            hbox:
                xpos 70 ypos 66
                spacing 10
                for idx, pg in enumerate(COLOR_PAGES):
                    textbutton ((("★ " if colorir_page_done(pg["id"]) else "") + pg["title"])):
                        action SetVariable("colorir_page", idx)
                        background (Solid("#ff6fa8") if idx == pi else Solid("#352b52"))
                        hover_background (Solid("#ff93c0") if idx == pi else Solid("#4a3d70"))
                        padding (14, 6)
                        text_size 14
                        text_color ("#3a0f27" if idx == pi else "#e8ddf5")
                        text_hover_color ("#2a081b" if idx == pi else "#ffffff")

            ## Papel do desenho
            frame:
                xpos 70 ypos 104
                xysize (596, 596)
                background Solid("#ffffff")
                padding (18, 18)

                fixed:
                    xysize (560, 560)
                    ## Cores já pintadas (atrás do traço)
                    for ri, mask_path in enumerate(page["masks"]):
                        if ri in fills:
                            add Transform(mask_path, matrixcolor=TintMatrix(fills[ri])) xysize (560, 560)
                    ## Traço do desenho por cima
                    add page["line"] xysize (560, 560)
                    ## Áreas clicáveis
                    for ri, mask_path in enumerate(page["masks"]):
                        imagebutton:
                            idle "empty.png"
                            hover Transform(mask_path, matrixcolor=TintMatrix("#ff5fa2"), alpha=0.35)
                            focus_mask mask_path
                            action Function(colorir_fill, pid, ri)

            ## Painel de cores
            frame:
                xpos 700 ypos 104
                xysize (520, 596)
                background Solid("#2a2142")
                padding (22, 18)

                vbox:
                    spacing 12
                    xfill True
                    text "Paleta" size 20 color "#ffe9f5"
                    text ("Cor escolhida: " + next((n for c, n in COLORIR_PALETTE if c == colorir_color), "?")) size 14 color "#c8b6dd"

                    grid 5 3:
                        spacing 12
                        for col, cname in COLORIR_PALETTE:
                            button:
                                xysize (74, 64)
                                background None
                                action SetVariable("colorir_color", col)
                                tooltip cname
                                if colorir_color == col:
                                    frame:
                                        align (0.5, 0.5)
                                        background Solid("#ffffff")
                                        padding (4, 4)
                                        add Solid(col) xysize (50, 50)
                                else:
                                    frame:
                                        align (0.5, 0.5)
                                        background Solid("#ffffff33")
                                        padding (4, 4)
                                        add Solid(col) xysize (50, 50)

                    null height 4
                    hbox:
                        spacing 14
                        textbutton "Limpar" action Function(colorir_clear_page, pid) background Solid("#3a2a5a") hover_background Solid("#5a3f8a") padding (16, 8) text_color "#e8ddf5" text_hover_color "#ffffff"
                        textbutton "Concluir desenho" action Function(colorir_finish, pid, len(page["masks"])) background Solid("#ff6fa8") hover_background Solid("#ff93c0") padding (18, 8) text_color "#3a0f27" text_hover_color "#2a081b"

                    text ("Partes coloridas: %d de %d" % (len(fills), len(page["masks"]))) size 14 color "#c8b6dd"
                    text "Dica: clique em uma parte branca para pintar com a cor escolhida." size 12 color "#8f84ab"



label colorir:
    call screen colorir_screen
    return
