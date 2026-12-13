*** Settings ***
Documentation    Fiche Robot du test SYS_SECU_FCT8_003.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_3}    SSS_FCT8_REQ_074
${exigences_cas_5}    SSS_FCT8_REQ_056
${exigences_cas_7}    SSS_FCT8_REQ_013
${base_cas_8}    SSS_FCT8_REQ_009
${exigences_cas_8}    ${base_cas_8}
${exigences_cas_9}    SSS_FCT8_REQ_051
${exigences_cas_11}    SSS_FCT8_REQ_024
${base_cas_12}    SSS_FCT8_REQ_071
${exigences_cas_12}    ${base_cas_12}, SSS_FCT8_REQ_099

*** Test Cases ***
Lancer le scénario nominal 1
    Documentation    @author: J. Martin
    ...    @requirements: SSS_FCT8_REQ_026 SSS_FCT8_REQ_009 SSS_FCT8_REQ_089
    ...    @writingStatus: en cours
    ...    @comment: cas limite
    Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 2
    Documentation    @author: J. Martin
    ...    @writingStatus: relu
    ...    @requirements: SSS_FCT8_REQ_089
    ...    @comment: cas limite
    Couper puis rétablir la liaison    ${DELAI}

Couper puis rétablir la liaison 3
    Documentation    @author: L. Petit
    ...    @writingStatus: en cours
    ...    @requirements: ${exigences_cas_3}
    ...    @comment: cas limite
    Contrôler les journaux

Provoquer le cas dégradé 4
    Documentation    @requirements: SSS_FCT8_REQ_047
    Contrôler les journaux    ${DELAI}

Vérifier l'affichage de l'IHM 5
    Documentation    @requirements: ${exigences_cas_5}
    Contrôler les journaux    ${DELAI}
    Provoquer le cas dégradé

Lancer le scénario nominal 6
    Documentation    @author: J. Martin
    ...    @writingStatus: en cours
    ...    @requirements: SSS_FCT8_REQ_110
    ...    @comment: à rejouer après chaque livraison
    Contrôler les journaux

Vérifier l'affichage de l'IHM 7
    Documentation    @requirements: ${exigences_cas_7}
    ...    @author: M. Moreau
    ...    @writingStatus: relu
    Lancer le scénario nominal    ${DELAI}

Contrôler les journaux 8
    Documentation    @author: M. Moreau
    ...    @requirements: ${exigences_cas_8}
    ...    @writingStatus: relu
    Couper puis rétablir la liaison    ${DELAI}
    Couper puis rétablir la liaison

Rejouer la séquence opérateur 9
    Documentation    @requirements: ${exigences_cas_9}
    Couper puis rétablir la liaison    ${DELAI}

Rejouer la séquence opérateur 10
    Documentation    @requirements: SSS_FCT8_REQ_099 SSS_FCT8_REQ_013
    Couper puis rétablir la liaison    ${DELAI}
    Lancer le scénario nominal
    Vérifier l'affichage de l'IHM    ${DELAI}

Vérifier l'affichage de l'IHM 11
    Documentation    @author: L. Petit
    ...    @requirements: ${exigences_cas_11}
    ...    @writingStatus: validé
    Provoquer le cas dégradé
    Contrôler les journaux    ${DELAI}

Couper puis rétablir la liaison 12
    Documentation    @requirements: ${exigences_cas_12}
    ...    @author: L. Petit
    ...    @writingStatus: brouillon
    ...    @comment: repris de la campagne V1
    Couper puis rétablir la liaison
    Contrôler les journaux    ${DELAI}
    Rejouer la séquence opérateur

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
