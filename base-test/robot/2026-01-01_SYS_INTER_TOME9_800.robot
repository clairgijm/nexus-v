*** Settings ***
Documentation    Fiche Robot du test SYS_INTER_TOME9_800.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_1}    SSS_TOME10_REQ_033
${exigences_cas_4}    SSS_TOME10_REQ_056 SSS_TOME9_REQ_030

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
    Documentation    @requirements: ${exigences_cas_1}
    Vérifier l'affichage de l'IHM
    Vérifier l'affichage de l'IHM    ${DELAI}
    Lancer le scénario nominal

Vérifier l'affichage de l'IHM 2
    Documentation    @author: P. Durand
    ...    @requirements: SSS_TOME10_REQ_028
    ...    @writingStatus: en cours
    ...    @comment: à rejouer après chaque livraison
    Provoquer le cas dégradé    ${DELAI}

Provoquer le cas dégradé 3
    Documentation    @requirements: SSS_TOME9_REQ_030
    Lancer le scénario nominal
    Rejouer la séquence opérateur

Vérifier l'affichage de l'IHM 4
    Documentation    @author: M. Moreau
    ...    @writingStatus: relu
    ...    @requirements: ${exigences_cas_4}
    Vérifier l'affichage de l'IHM
    Contrôler les journaux
    Couper puis rétablir la liaison

Provoquer le cas dégradé 5
    Documentation    @requirements: SSS_TOME10_REQ_031 SSS_TOME10_REQ_056
    Vérifier l'affichage de l'IHM
    Provoquer le cas dégradé
    Vérifier l'affichage de l'IHM

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
