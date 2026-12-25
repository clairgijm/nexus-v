*** Settings ***
Documentation    @title: Fiche Robot du test SYS_SECU_TOME7_004
...    @author: J. Martin
...    @writingStatus: validé
...    @requirements: SSS_TOME7_REQ_098, SSS_TOME7_REQ_110, ${exigences_cas_2}, SSS_TOME7_REQ_030,
...    SSS_TOME7_REQ_034, SSS_TOME7_REQ_062, SSS_TOME7_REQ_004, SSS_TOME7_REQ_068,
...    SSS_TOME7_REQ_019
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_1}    SSS_TOME7_REQ_098
${exigences_cas_2}    SSS_TOME7_REQ_043, SSS_TOME7_REQ_023
${exigences_cas_4}    SSS_TOME7_REQ_062,SSS_TOME7_REQ_004,SSS_TOME7_REQ_098

*** Test Cases ***
Couper puis rétablir la liaison 1
    Couper puis rétablir la liaison
    Vérifier l'affichage de l'IHM    ${DELAI}
    Provoquer le cas dégradé    requirements=${exigences_cas_1},SSS_TOME7_REQ_110

Contrôler les journaux 2
    Provoquer le cas dégradé
    ...    requirements=${exigences_cas_2}

Contrôler les journaux 3
    Lancer le scénario nominal    ${DELAI}
    Contrôler les journaux    requirements=SSS_TOME7_REQ_030, SSS_TOME7_REQ_034, SSS_TOME7_REQ_062    mode=nominal

Contrôler les journaux 4
    Contrôler les journaux
    Provoquer le cas dégradé    requirements=${exigences_cas_4}
    Rejouer la séquence opérateur

Contrôler les journaux 5
    Contrôler les journaux    requirements=SSS_TOME7_REQ_068

Vérifier l'affichage de l'IHM 6
    Couper puis rétablir la liaison    requirements=SSS_TOME7_REQ_004    mode=nominal
    Lancer le scénario nominal
    Rejouer la séquence opérateur

Rejouer la séquence opérateur 7
    Rejouer la séquence opérateur    ${DELAI}    requirements=SSS_TOME7_REQ_019    mode=nominal
    Contrôler les journaux

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
