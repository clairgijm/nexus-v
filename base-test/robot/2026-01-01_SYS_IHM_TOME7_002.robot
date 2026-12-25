*** Settings ***
Documentation    Fiche Robot du test SYS_IHM_TOME7_002.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${base_cas_1}    SSS_TOME7_REQ_076,SSS_TOME7_REQ_117
${exigences_cas_1}    ${base_cas_1}, SSS_TOME7_REQ_047 SSS_TOME7_REQ_013
${exigences_cas_3}    SSS_TOME7_REQ_026
${exigences_cas_5}    SSS_TOME7_REQ_011

*** Test Cases ***
Lancer le scénario nominal 1
    Documentation    @author: J. Martin
    ...    @requirements: ${exigences_cas_1} SSS_TOME7_REQ_107 SSS_TOME7_REQ_086
    ...    @writingStatus: relu
    ...    @comment: repris de la campagne V1
    Rejouer la séquence opérateur

Contrôler les journaux 2
    Documentation    @requirements: SSS_TOME7_REQ_024 SSS_TOME7_REQ_061 SSS_TOME7_REQ_026 SSS_TOME7_REQ_050
    Couper puis rétablir la liaison
    Lancer le scénario nominal

Provoquer le cas dégradé 3
    Documentation    @author: M. Moreau
    ...    @requirements: ${exigences_cas_3} SSS_TOME7_REQ_063
    ...    @writingStatus: en cours
    ...    @comment: dépend du simulateur
    Rejouer la séquence opérateur

Vérifier l'affichage de l'IHM 4
    Documentation    @author: M. Moreau
    ...    @writingStatus: relu
    ...    @requirements: SSS_TOME7_REQ_086 SSS_TOME7_REQ_001
    ...    @comment: repris de la campagne V1
    Contrôler les journaux
    Lancer le scénario nominal
    Provoquer le cas dégradé

Couper puis rétablir la liaison 5
    Documentation    @author: C. Bernard
    ...    @writingStatus: en cours
    ...    @comment: repris de la campagne V1
    ...    @requirements: ${exigences_cas_5} SSS_TOME7_REQ_077
    Rejouer la séquence opérateur
    Couper puis rétablir la liaison    ${DELAI}

Contrôler les journaux 6
    Documentation    @requirements: SSS_TOME7_REQ_081 SSS_TOME7_REQ_107
    Lancer le scénario nominal

Vérifier l'affichage de l'IHM 7
    Documentation    @author: P. Durand
    ...    @writingStatus: relu
    ...    @requirements: SSS_TOME7_REQ_006 SSS_TOME7_REQ_013
    ...    @comment: repris de la campagne V1
    Couper puis rétablir la liaison
    Couper puis rétablir la liaison
    Lancer le scénario nominal    ${DELAI}

Couper puis rétablir la liaison 8
    Documentation    @requirements: SSS_TOME7_REQ_093 SSS_TOME7_REQ_050
    Lancer le scénario nominal    ${DELAI}
    Rejouer la séquence opérateur    ${DELAI}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
