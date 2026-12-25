*** Settings ***
Documentation    Fiche Robot du test SYS_SECU_TOME8_003.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_2}    SSS_TOME8_REQ_123
${exigences_cas_4}    SSS_TOME8_REQ_046
${exigences_cas_5}    SSS_TOME8_REQ_019
${exigences_cas_7}    SSS_TOME8_REQ_039
${base_cas_8}    SSS_TOME8_REQ_059
${exigences_cas_8}    ${base_cas_8}
${exigences_cas_9}    SSS_TOME8_REQ_058
${exigences_cas_11}    SSS_TOME8_REQ_075 SSS_TOME8_REQ_092
${base_cas_12}    SSS_TOME8_REQ_100
${exigences_cas_12}    ${base_cas_12}

*** Test Cases ***
Lancer le scénario nominal 1
    Documentation    @requirements: SSS_TOME8_REQ_082 SSS_TOME8_REQ_123
    Couper puis rétablir la liaison    ${DELAI}
    Provoquer le cas dégradé

Rejouer la séquence opérateur 2
    Documentation    @author: P. Durand
    ...    @writingStatus: relu
    ...    @requirements: ${exigences_cas_2}
    ...    @comment: dépend du simulateur
    Lancer le scénario nominal

Vérifier l'affichage de l'IHM 3
    Documentation    @requirements: SSS_TOME8_REQ_017 SSS_TOME8_REQ_058
    Rejouer la séquence opérateur

Rejouer la séquence opérateur 4
    Documentation    @requirements: ${exigences_cas_4}
    Provoquer le cas dégradé    ${DELAI}
    Contrôler les journaux    ${DELAI}

Vérifier l'affichage de l'IHM 5
    Documentation    @requirements: ${exigences_cas_5}
    Contrôler les journaux    ${DELAI}
    Provoquer le cas dégradé

Lancer le scénario nominal 6
    Documentation    @author: J. Martin
    ...    @writingStatus: en cours
    ...    @requirements: SSS_TOME8_REQ_061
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
    Documentation    @requirements: SSS_TOME8_REQ_116
    Couper puis rétablir la liaison    ${DELAI}
    Lancer le scénario nominal
    Vérifier l'affichage de l'IHM    ${DELAI}

Vérifier l'affichage de l'IHM 11
    Documentation    @author: L. Petit
    ...    @requirements: ${exigences_cas_11}
    ...    @writingStatus: validé
    Provoquer le cas dégradé
    Contrôler les journaux    ${DELAI}

Lancer le scénario nominal 12
    Documentation    @requirements: ${exigences_cas_12}
    Couper puis rétablir la liaison
    Lancer le scénario nominal    ${DELAI}

Couper puis rétablir la liaison 13
    Documentation    @requirements: SSS_TOME8_REQ_073 SSS_TOME8_REQ_082
    ...    @author: M. Moreau
    ...    @writingStatus: validé
    Vérifier l'affichage de l'IHM
    Contrôler les journaux

Contrôler les journaux 14
    Documentation    @author: C. Bernard
    ...    @writingStatus: en cours
    ...    @requirements: SSS_TOME8_REQ_092
    ...    @comment: cas limite
    Provoquer le cas dégradé    ${DELAI}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
