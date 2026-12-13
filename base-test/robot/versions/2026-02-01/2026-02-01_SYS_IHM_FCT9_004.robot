*** Settings ***
Documentation    Fiche Robot du test SYS_IHM_FCT9_004.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_1}    SSS_FCT9_REQ_047 SSS_FCT9_REQ_009 SSS_FCT9_REQ_063 SSS_FCT9_REQ_072 SSS_FCT9_REQ_034
${exigences_cas_2}    SSS_FCT9_REQ_119,SSS_FCT9_REQ_044,SSS_FCT9_REQ_042

*** Test Cases ***
Couper puis rétablir la liaison 1
    Documentation    @author: C. Bernard
    ...    @writingStatus: relu
    ...    @requirements: ${exigences_cas_1}
    Vérifier l'affichage de l'IHM
    Provoquer le cas dégradé    ${DELAI}

Provoquer le cas dégradé 2
    Documentation    @author: C. Bernard
    ...    @requirements: ${exigences_cas_2} SSS_FCT9_REQ_034 SSS_FCT9_REQ_047 SSS_FCT9_REQ_009
    ...    @writingStatus: validé
    ...    @comment: à rejouer après chaque livraison
    Vérifier l'affichage de l'IHM

Vérifier l'affichage de l'IHM 3
    Documentation    @requirements: SSS_FCT9_REQ_019 SSS_FCT9_REQ_117 SSS_FCT9_REQ_118 SSS_FCT9_REQ_084 SSS_FCT9_REQ_042
    Vérifier l'affichage de l'IHM
    Couper puis rétablir la liaison

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
