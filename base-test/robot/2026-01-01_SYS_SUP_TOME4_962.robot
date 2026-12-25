*** Settings ***
Documentation    Fiche Robot du test SYS_SUP_TOME4_962.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_1}    SSS_TOME4_REQ_097,SSS_TOME4_REQ_130

*** Test Cases ***
Couper puis rétablir la liaison 1
    Documentation    @author: L. Petit
    ...    @requirements: ${exigences_cas_1}
    ...    @writingStatus: relu
    ...    @comment: cas limite
    Contrôler les journaux
    Lancer le scénario nominal

Vérifier l'affichage de l'IHM 2
    Documentation    @author: L. Petit
    ...    @writingStatus: validé
    ...    @requirements: SSS_TOME4_REQ_025
    Couper puis rétablir la liaison    ${DELAI}
    Rejouer la séquence opérateur

Couper puis rétablir la liaison 3
    Documentation    @author: J. Martin
    ...    @writingStatus: en cours
    ...    @requirements: SSS_TOME4_REQ_028
    ...    @comment: cas limite
    Lancer le scénario nominal

Couper puis rétablir la liaison 4
    Documentation    @requirements: SSS_TOME4_REQ_100 SSS_TOME4_REQ_028
    Rejouer la séquence opérateur    ${DELAI}

Rejouer la séquence opérateur 5
    Documentation    @requirements: SSS_TOME4_REQ_130
    ...    @author: J. Martin
    ...    @writingStatus: en cours
    Vérifier l'affichage de l'IHM
    Provoquer le cas dégradé
    Couper puis rétablir la liaison

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
