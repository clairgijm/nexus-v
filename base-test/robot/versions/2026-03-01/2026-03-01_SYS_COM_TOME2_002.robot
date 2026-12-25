*** Settings ***
Documentation    @title: Fiche Robot du test SYS_COM_TOME2_002
...    @author: M. Moreau
...    @writingStatus: validé
...    @requirements: SSS_TOME2_REQ_110, SSS_TOME2_REQ_121, SSS_TOME2_REQ_031, SSS_TOME2_REQ_038,
...    SSS_TOME2_REQ_090, SSS_TOME2_REQ_097, SSS_TOME2_REQ_072, ${exigences_cas_6},
...    SSS_TOME2_REQ_143, SSS_TOME2_REQ_032, SSS_TOME2_REQ_019, SSS_TOME2_REQ_052
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_1}    SSS_TOME2_REQ_110
${base_cas_5}    SSS_TOME2_REQ_072
${exigences_cas_5}    ${base_cas_5}
${exigences_cas_6}    SSS_TOME2_REQ_052

*** Test Cases ***
Couper puis rétablir la liaison 1
    Lancer le scénario nominal    requirements=${exigences_cas_1}, SSS_TOME2_REQ_121
    Lancer le scénario nominal

Lancer le scénario nominal 2
    Contrôler les journaux    requirements=SSS_TOME2_REQ_031    timeout=30
    Rejouer la séquence opérateur
    Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 3
    Contrôler les journaux    ${DELAI}    requirements=SSS_TOME2_REQ_038,SSS_TOME2_REQ_090    mode=nominal
    Lancer le scénario nominal

Rejouer la séquence opérateur 4
    Couper puis rétablir la liaison
    ...    requirements=SSS_TOME2_REQ_097

Couper puis rétablir la liaison 5
    Rejouer la séquence opérateur    requirements=${exigences_cas_5}
    Provoquer le cas dégradé

Vérifier l'affichage de l'IHM 6
    Couper puis rétablir la liaison    requirements=${exigences_cas_6}    timeout=30
    Rejouer la séquence opérateur    ${DELAI}

Couper puis rétablir la liaison 7
    Contrôler les journaux
    Contrôler les journaux
    Vérifier l'affichage de l'IHM    ${DELAI}    requirements=SSS_TOME2_REQ_143

Rejouer la séquence opérateur 8
    Provoquer le cas dégradé    ${DELAI}    requirements=SSS_TOME2_REQ_032,SSS_TOME2_REQ_031

Couper puis rétablir la liaison 9
    Rejouer la séquence opérateur
    Rejouer la séquence opérateur    requirements=SSS_TOME2_REQ_019, SSS_TOME2_REQ_052
    Lancer le scénario nominal

Contrôler les journaux 10
    Provoquer le cas dégradé    requirements=SSS_TOME2_REQ_090

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
