## script.rpy - ponto de entrada do protótipo
## O jogo abre na criação do protagonista (nome e pronomes) e depois no Hub (quarto).

label start:
    if not player_setup_done:
        call screen customize_screen(True)
    call screen hub_screen
    return
