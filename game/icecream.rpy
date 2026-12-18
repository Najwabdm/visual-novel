## ============================================================
##  icecream.rpy
##  Minigame do quiosque de sorvete na praia.
##  Na primeira ida, Lia pede um sorvete e, no meio do pedido,
##  confundem o protagonista com um funcionário. Depois disso
##  ele atende clientes para ganhar dinheiro. Nas próximas idas,
##  o aviso vira: "Te confundiram de novo, mas dinheiro é
##  dinheiro, né?"
##
##  Como chamar:
##    - da história:   call icecream_shift
##    - de uma tela:   action CallInNewContext("icecream_shift")
## ============================================================

## Animação do topping secreto.
transform ic_blink:
    alpha 1.0
    linear 0.5 alpha 0.3
    linear 0.5 alpha 1.0
    repeat


init python:

    IC_FLAVORS = [
        "plombir", "pistachios", "mango", "strawberry", "blueberry",
        "peach", "caramel", "chocolate", "mintchoco",
    ]

    IC_FLAVOR_NAMES = {
        "plombir": "Plombir",
        "pistachios": "Pistache",
        "mango": "Manga",
        "strawberry": "Morango",
        "blueberry": "Mirtilo",
        "peach": "Pêssego",
        "caramel": "Caramelo",
        "chocolate": "Chocolate",
        "mintchoco": "Menta com chocolate",
    }

    IC_CUSTOMERS = ["customer_1", "customer_2", "customer_3"]

    def ic_format_order(flavors):
        counts = {}
        order_seen = []
        for f in flavors:
            if f not in counts:
                counts[f] = 0
                order_seen.append(f)
            counts[f] += 1
        parts = []
        for f in order_seen:
            qty = counts[f]
            name = IC_FLAVOR_NAMES.get(f, f)
            if qty == 1:
                parts.append("1 bola de " + name)
            else:
                parts.append("%d bolas de %s" % (qty, name))
        if len(parts) == 1:
            txt = parts[0]
        elif len(parts) == 2:
            txt = parts[0] + " e " + parts[1]
        else:
            txt = ", ".join(parts[:-1]) + " e " + parts[-1]
        return txt

    def ic_reset_scoops():
        store.ic_scoops = []
        store.ic_secret_added = False
        renpy.restart_interaction()

    def ic_add_scoop(flavor):
        if store.ic_secret_added:
            return
        if len(store.ic_scoops) >= 3:
            renpy.notify("Máximo de 3 bolas por sorvete.")
            return
        if len(store.ic_scoops) >= len(store.ic_order):
            renpy.notify("O pedido já está completo. Envie ou reinicie.")
            return
        store.ic_scoops.append(flavor)
        renpy.notify("Adicionado: " + IC_FLAVOR_NAMES.get(flavor, flavor))
        renpy.restart_interaction()

    def ic_add_secret():
        if store.ic_secret_added:
            return
        store.ic_secret_added = True
        renpy.notify("Coração de morango adicionado! Gorjeta secreta!")
        renpy.restart_interaction()

    def ic_start_shift():
        ## Pedidos da Lia (o primeiro, sempre) e dos clientes.
        orders = []

        lia_options = [
            ["strawberry", "caramel"],
            ["strawberry", "plombir"],
            ["mango", "caramel"],
        ]
        lia_flavors = renpy.random.choice(lia_options)
        orders.append({
            "who": "Lia",
            "img": None,
            "flavors": list(lia_flavors),
            "text": "Lia: \"Quero um sorvete de %s. Você escolhe o resto.\"" % IC_FLAVOR_NAMES[lia_flavors[0]],
            "pay": 0,
        })

        customer_lines = [
            "Me vê um sorvete, por favor!",
            "Oi! Pode fazer o meu pedido?",
            "Quero experimentar um sabor novo hoje.",
            "Tô com pressa, mas não abro mão do sorvete.",
        ]
        for cimg in IC_CUSTOMERS:
            n = renpy.random.randint(1, 3)
            flavors = [renpy.random.choice(IC_FLAVORS) for _ in range(n)]
            orders.append({
                "who": "Cliente",
                "img": cimg,
                "flavors": flavors,
                "text": renpy.random.choice(customer_lines),
                "pay": renpy.random.randint(10, 18),
            })

        store.ic_orders = orders
        store.ic_order_index = 0
        store.ic_earned = 0
        store.ic_secret_tips = 0
        store.ic_scoops = []
        store.ic_secret_added = False
        store.ic_order = []
        store.ic_customer_img = None
        store.ic_order_text = ""
        store.ic_order_who = ""
        store.ic_order_line = ""

    def ic_load_order(index):
        o = store.ic_orders[index]
        store.ic_order = list(o["flavors"])
        store.ic_customer_img = o["img"]
        store.ic_order_who = o["who"]
        store.ic_order_line = o["text"]
        store.ic_order_text = ic_format_order(o["flavors"])
        store.ic_scoops = []
        store.ic_secret_added = False


## ============================================================
##  Estado do minigame
## ============================================================
default ic_orders = []
default ic_order_index = 0
default ic_earned = 0
default ic_secret_tips = 0
default ic_scoops = []
default ic_secret_added = False
default ic_order = []
default ic_customer_img = None
default ic_order_text = ""
default ic_order_who = ""
default ic_order_line = ""
default icecream_visits = 0


## ============================================================
##  Aviso / diálogo simples em tela cheia
## ============================================================
screen ic_notice_screen(message):
    modal True
    fixed:
        style_prefix "custom"
        add Solid("#000000cc")
        frame:
            align (0.5, 0.5)
            xsize 900
            background Solid("#241c33")
            padding (34, 28)
            vbox:
                spacing 22
                text message size 26 color "#e8ddf5" xalign 0.5 textalign 0.5
                textbutton "Continuar" action Return() xalign 0.5 text_size 24


## ============================================================
##  Tela do quiosque de sorvete (1920x1080, arte do template)
## ============================================================
screen icecream_screen():
    modal True
    fixed:
        style_prefix "custom"

        add "bg_kiosk"

        ## Placa do pedido
        frame:
            xalign 0.97
            yalign 0.03
            xmaximum 560
            background "#fff6e8ee"
            padding (20, 12)
            vbox:
                spacing 4
                text "PEDIDO" size 17 color "#d1568a"
                text ic_order_text color "#241700" size 26
                if ic_order_line:
                    text ic_order_line color "#6b4a1a" size 19

        ## Cliente ou Lia
        if ic_customer_img:
            add ic_customer_img xalign 0.27 yalign 0.93
        else:
            frame:
                xalign 0.27 yalign 0.93
                xysize (230, 460)
                background Solid("#3a2333")
                vbox:
                    align (0.5, 0.5)
                    spacing 12
                    text "Lia" size 40 color "#f0a6c2" xalign 0.5
                    text "cliente especial" size 18 color "#cbbddb" xalign 0.5

        ## Vitrine: botões invisíveis com máscara por sabor
        imagebutton:
            idle "empty.png"
            hover "icecream/mask_plombir.png"
            focus_mask "icecream/mask_plombir.png"
            action Function(ic_add_scoop, "plombir")

        imagebutton:
            idle "empty.png"
            hover "icecream/mask_pistachios.png"
            focus_mask "icecream/mask_pistachios.png"
            action Function(ic_add_scoop, "pistachios")

        imagebutton:
            idle "empty.png"
            hover "icecream/mask_mango.png"
            focus_mask "icecream/mask_mango.png"
            action Function(ic_add_scoop, "mango")

        imagebutton:
            idle "empty.png"
            hover "icecream/mask_strawberry.png"
            focus_mask "icecream/mask_strawberry.png"
            action Function(ic_add_scoop, "strawberry")

        imagebutton:
            idle "empty.png"
            hover "icecream/mask_blueberry.png"
            focus_mask "icecream/mask_blueberry.png"
            action Function(ic_add_scoop, "blueberry")

        imagebutton:
            idle "empty.png"
            hover "icecream/mask_peach.png"
            focus_mask "icecream/mask_peach.png"
            action Function(ic_add_scoop, "peach")

        imagebutton:
            idle "empty.png"
            hover "icecream/mask_caramel.png"
            focus_mask "icecream/mask_caramel.png"
            action Function(ic_add_scoop, "caramel")

        imagebutton:
            idle "empty.png"
            hover "icecream/mask_chocolate.png"
            focus_mask "icecream/mask_chocolate.png"
            action Function(ic_add_scoop, "chocolate")

        imagebutton:
            idle "empty.png"
            hover "icecream/mask_mintchoco.png"
            focus_mask "icecream/mask_mintchoco.png"
            action Function(ic_add_scoop, "mintchoco")

        ## Montagem do sorvete (sobre o balcão)
        add "icecream/cone_base.png" xpos 1060 ypos 650 anchor (0.5, 0.5)

        for i, flavor in enumerate(ic_scoops):
            add ("icecream/scoop_" + flavor + ".png") xpos 1060 ypos (460 - i * 62) anchor (0.5, 0.5)

        if ic_secret_added:
            add "icecream/heart.png" xpos 1060 ypos 430 anchor (1.0, 0.9) rotate -10

        $ matched = (len(ic_order) > 0) and (ic_scoops == ic_order)
        $ can_secret = matched and not ic_secret_added

        ## Enviar / Reiniciar
        if ic_scoops:
            if matched:
                frame:
                    xalign 0.88 yalign 0.88
                    background "#e8f5e9f0"
                    padding (26, 10)
                    textbutton "Entregar" action Return(True) text_size 32 text_idle_color "#1b5e20" text_hover_color "#2e7d32"
            else:
                frame:
                    xalign 0.88 yalign 0.88
                    background "#ffe9e9f0"
                    padding (26, 10)
                    textbutton "Entregar" action Return(False) text_size 32 text_idle_color "#b71c1c" text_hover_color "#d32f2f"

            frame:
                xalign 0.14 yalign 0.88
                background "#ffffffdd"
                padding (26, 10)
                textbutton "Reiniciar" action Function(ic_reset_scoops) text_size 32 text_idle_color "#3a2a10" text_hover_color "#000000"
        else:
            frame:
                xalign 0.5 yalign 0.88
                background "#fff6e8dd"
                padding (18, 8)
                text "Escolha os sabores na vitrine" size 24 color "#241700"

        ## Topping secreto (coração)
        if can_secret:
            imagebutton:
                idle "icecream/mask_heart.png"
                hover "icecream/mask_heart.png"
                focus_mask True
                action Function(ic_add_secret)
                at ic_blink

        ## Sair do quiosque
        frame:
            xalign 0.99 yalign 0.99
            background "#120f1acc"
            padding (16, 6)
            textbutton "Sair do quiosque" action Return("exit") text_size 20 text_idle_color "#e8ddf5" text_hover_color "#ffffff"


## ============================================================
##  Fluxo do turno
## ============================================================
label icecream_shift:
    $ ic_start_shift()

    if icecream_visits > 0:
        call screen ic_notice_screen("Te confundiram de novo, mas dinheiro é dinheiro, né?")
    else:
        call screen ic_notice_screen("Você foi até o quiosque de sorvete da praia com a Lia. Ela pediu um sorvete.")

    while ic_order_index < len(ic_orders):
        $ ic_load_order(ic_order_index)
        $ ic_result = renpy.call_screen("icecream_screen")

        if ic_result == "exit":
            jump ic_finish

        if ic_result:
            $ o = ic_orders[ic_order_index]
            if o["who"] == "Lia":
                $ store.affinity["Lia"] = min(100, store.affinity.get("Lia", 0) + 3)
                $ store.computer_messages.append("Você fez um sorvete para a Lia na praia.")
                call screen ic_notice_screen("Lia: \"Ficou perfeito! Obrigada, [player_name].\"")
                call screen ic_notice_screen("Confundiram você com um funcionário do quiosque! Os clientes começam a fazer pedidos. Já que está aqui, melhor ganhar um dinheiro.")
            else:
                $ gain = o["pay"]
                if ic_secret_added:
                    $ gain += 6
                    $ store.ic_secret_tips += 1
                    $ store.computer_messages.append("Gorjeta secreta no quiosque: +R$ 6.")
                $ store.ic_earned += gain
                $ store.money += gain
                $ store.computer_messages.append("Você vendeu um sorvete na praia: +R$ %d." % gain)
                $ renpy.notify("Sorvete entregue! +R$ %d" % gain)
            $ ic_order_index += 1
        else:
            $ renpy.notify("Não foi isso que o cliente pediu. Tente de novo!")
            $ ic_reset_scoops()

    jump ic_finish


label ic_finish:
    $ store.icecream_visits += 1
    $ store.icecream_last_earned = store.ic_earned
    if ic_earned > 0:
        call screen ic_notice_screen("Fim do turno no quiosque! Você ganhou R$ [ic_earned].")
    else:
        call screen ic_notice_screen("Você saiu do quiosque sem terminar o turno.")
    return

default icecream_last_earned = 0
