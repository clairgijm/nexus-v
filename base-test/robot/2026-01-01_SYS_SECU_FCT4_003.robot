*** Settings ***
Documentation    Fiche Robot du test SYS_SECU_FCT4_003.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_1}    SSS_FCT4_REQ_118,SSS_FCT4_REQ_092,SSS_FCT4_REQ_018,SSS_FCT4_REQ_037
${exigences_cas_4}    SSS_FCT4_REQ_081

*** Test Cases ***
Contrôler les journaux 1
    Documentation    @author: L. Petit
    ...    @requirements: ${exigences_cas_1}
    ...    @writingStatus: brouillon
    Vérifier l'affichage de l'IHM
    Couper puis rétablir la liaison

Couper puis rétablir la liaison 2
    Documentation    @requirements: SSS_FCT4_REQ_068 SSS_FCT4_REQ_056 SSS_FCT4_REQ_128 SSS_FCT4_REQ_074
    Rejouer la séquence opérateur    ${DELAI}
    Lancer le scénario nominal

Provoquer le cas dégradé 3
    Documentation    @requirements: SSS_FCT4_REQ_077 SSS_FCT4_REQ_135 SSS_FCT4_REQ_111 SSS_FCT4_REQ_128 SSS_FCT4_REQ_056
    Contrôler les journaux
    Contrôler les journaux

Couper puis rétablir la liaison 4
    Documentation    @author: J. Martin
    ...    @requirements: ${exigences_cas_4} SSS_FCT4_REQ_074 SSS_FCT4_REQ_072 SSS_FCT4_REQ_068
    ...    @writingStatus: relu
    ...    @comment: dépend du simulateur
    Provoquer le cas dégradé

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
