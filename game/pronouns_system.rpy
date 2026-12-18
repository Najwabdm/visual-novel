## ============================================================
##  pronouns_system.rpy
##  Nome e pronomes do protagonista.
##  O protagonista não tem sexo definido: o jogador escolhe
##  como quer ser chamado.
## ============================================================

init python:

    ## --------------------------------------------------------
    ##  Conjuntos de pronomes
    ##    subj -> ele / ela / elu / ile
    ##    poss -> dele / dela / delu / dile
    ##    obj  -> o / a / e / e
    ##    adj  -> final de adjetivo: bonito / bonita / bonite
    ##  Em diálogos use: [player_name], [pron_subj], [pron_poss],
    ##  [pron_obj] e [pron_adj].
    ## --------------------------------------------------------
    PRONOUN_SETS = {
        "ele/dele": {"subj": "ele", "poss": "dele", "obj": "o", "adj": "o"},
        "ela/dela": {"subj": "ela", "poss": "dela", "obj": "a", "adj": "a"},
        "elu/delu": {"subj": "elu", "poss": "delu", "obj": "e", "adj": "e"},
        "ile/dile": {"subj": "ile", "poss": "dile", "obj": "e", "adj": "e"},
    }

    PRONOUN_KEYS = list(PRONOUN_SETS.keys())

    def apply_pronouns(key=None):
        key = key or store.player_pronouns
        if key not in PRONOUN_SETS:
            key = "elu/delu"
        store.player_pronouns = key
        p = PRONOUN_SETS[key]
        store.pron_subj = p["subj"]
        store.pron_poss = p["poss"]
        store.pron_obj = p["obj"]
        store.pron_adj = p["adj"]

    def apply_customize():
        name = (store.player_name or "").strip()
        if not name:
            name = "Alex"
        store.player_name = name[:16]
        apply_pronouns()
        store.player_setup_done = True
        renpy.restart_interaction()

    def pron_preview():
        p = PRONOUN_SETS.get(store.player_pronouns, PRONOUN_SETS["elu/delu"])
        s = p["subj"].capitalize()
        name = store.player_name or "Alex"
        return "%s chegou em casa. %s está com sono. O quarto é %s." % (name, s, p["poss"])


## ============================================================
##  Estado (default = compatível com Save/Load)
## ============================================================
default player_name = "Alex"
default player_pronouns = "elu/delu"
default pron_subj = "elu"
default pron_poss = "delu"
default pron_obj = "e"
default pron_adj = "e"
default player_setup_done = False


## ============================================================
##  Tela de criação / edição do protagonista
## ============================================================
screen customize_screen(first_time=True):
    modal True
    fixed:
        at custom_zoom
        xysize (1280, 720)
        style_prefix "custom"
        add Solid("#14101d")

        frame:
            align (0.5, 0.5)
            xysize (660, 540)
            background Solid("#20192b")
            padding (30, 24)

            vbox:
                spacing 16

                text "Quem é você?" size 26 color "#e8ddf5" xalign 0.5
                text "Escolha seu nome e seus pronomes. Dá para mudar depois no guarda-roupa." size 14 color "#9d8fb8" xalign 0.5

                hbox:
                    spacing 12
                    text "Nome" size 18 color "#cbbddb" yalign 0.5
                    frame:
                        background Solid("#14101d")
                        padding (10, 8)
                        xsize 320
                        input:
                            value VariableInputValue("player_name")
                            length 16
                            color "#e8ddf5"

                text "Pronomes" size 18 color "#cbbddb"

                hbox:
                    spacing 10
                    xalign 0.5
                    for key in PRONOUN_KEYS:
                        textbutton key action SetVariable("player_pronouns", key) selected (player_pronouns == key)

                frame:
                    background Solid("#14101d")
                    padding (14, 12)
                    xfill True
                    text pron_preview() size 15 color "#c8d6e8"

                if first_time:
                    textbutton "Começar" action [Function(apply_customize), Return()] xalign 0.5
                else:
                    textbutton "Salvar" action [Function(apply_customize), Hide("customize_screen")] xalign 0.5
