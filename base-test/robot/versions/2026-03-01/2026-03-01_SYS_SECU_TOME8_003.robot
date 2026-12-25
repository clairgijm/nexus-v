*** Settings ***
Documentation    @title: Fiche Robot du test SYS_SECU_TOME8_003
...    @author: J. Martin
...    @writingStatus: relu
...    @comment: à rejouer après chaque livraison
...    @requirements: ${exigences_cas_1}, SSS_TOME8_REQ_039, SSS_TOME8_REQ_017, ${exigences_cas_3},
...    SSS_TOME8_REQ_123, SSS_TOME8_REQ_116, SSS_TOME8_REQ_092, SSS_TOME8_REQ_058,
...    SSS_TOME8_REQ_075, SSS_TOME8_REQ_073, SSS_TOME8_REQ_059, SSS_TOME8_REQ_046,
...    SSS_TOME8_REQ_019, SSS_TOME8_REQ_100, SSS_TOME8_REQ_061
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_1}    SSS_TOME8_REQ_082
${exigences_cas_3}    SSS_TOME8_REQ_058
${exigences_cas_9}    SSS_TOME8_REQ_046

*** Test Cases ***
Rejouer la séquence opérateur 1
    Provoquer le cas dégradé    requirements=${exigences_cas_1},SSS_TOME8_REQ_039    mode=nominal

Provoquer le cas dégradé 2
    Vérifier l'affichage de l'IHM    requirements=SSS_TOME8_REQ_017

Couper puis rétablir la liaison 3
    Provoquer le cas dégradé    ${DELAI}    requirements=${exigences_cas_3}    mode=nominal

Couper puis rétablir la liaison 4
    Contrôler les journaux    requirements=SSS_TOME8_REQ_123
    Provoquer le cas dégradé
    Rejouer la séquence opérateur

Couper puis rétablir la liaison 5
    Couper puis rétablir la liaison    ${DELAI}
    Provoquer le cas dégradé
    Couper puis rétablir la liaison    ${DELAI}
    ...    requirements=SSS_TOME8_REQ_116

Lancer le scénario nominal 6
    Vérifier l'affichage de l'IHM    ${DELAI}    requirements=SSS_TOME8_REQ_092, SSS_TOME8_REQ_058

Vérifier l'affichage de l'IHM 7
    Vérifier l'affichage de l'IHM    ${DELAI}    requirements=SSS_TOME8_REQ_075,SSS_TOME8_REQ_092    timeout=30

Rejouer la séquence opérateur 8
    Provoquer le cas dégradé    requirements=SSS_TOME8_REQ_073,SSS_TOME8_REQ_059
    Provoquer le cas dégradé    ${DELAI}

Contrôler les journaux 9
    Couper puis rétablir la liaison    ${DELAI}
    ...    requirements=${exigences_cas_9}
    Rejouer la séquence opérateur    ${DELAI}

Vérifier l'affichage de l'IHM 10
    Couper puis rétablir la liaison
    Lancer le scénario nominal
    ...    requirements=SSS_TOME8_REQ_019,SSS_TOME8_REQ_046

Provoquer le cas dégradé 11
    Rejouer la séquence opérateur
    ...    requirements=SSS_TOME8_REQ_100    retries=3
    Contrôler les journaux

Lancer le scénario nominal 12
    Contrôler les journaux
    Provoquer le cas dégradé
    ...    requirements=SSS_TOME8_REQ_061    retries=3

Provoquer le cas dégradé 13
    Rejouer la séquence opérateur    requirements=SSS_TOME8_REQ_059

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
