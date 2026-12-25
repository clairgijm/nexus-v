*** Settings ***
Documentation    @title: Fiche Robot du test SYS_COM_TOME5_003
...    @author: P. Durand
...    @writingStatus: relu
...    @requirements: ${exigences_cas_1}, SSS_TOME5_REQ_081, SSS_TOME5_REQ_121, SSS_TOME5_REQ_017,
...    SSS_TOME5_REQ_105, ${exigences_cas_2}, SSS_TOME5_REQ_125, SSS_TOME5_REQ_060,
...    SSS_TOME5_REQ_036, SSS_TOME5_REQ_070, SSS_TOME5_REQ_066, SSS_TOME5_REQ_049,
...    ${exigences_cas_5}, ${exigences_cas_6}, SSS_TOME5_REQ_021, SSS_TOME5_REQ_039,
...    SSS_TOME5_REQ_027, ${exigences_cas_8}, SSS_TOME5_REQ_112, SSS_TOME5_REQ_046
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_1}    SSS_TOME5_REQ_097
${exigences_cas_2}    SSS_TOME5_REQ_121
${base_cas_4}    SSS_TOME5_REQ_066
${exigences_cas_4}    ${base_cas_4}, SSS_TOME5_REQ_049
${exigences_cas_5}    SSS_TOME5_REQ_019,SSS_TOME5_REQ_079
${exigences_cas_6}    SSS_TOME5_REQ_017
${exigences_cas_8}    SSS_TOME5_REQ_046,SSS_TOME5_REQ_105

*** Test Cases ***
Provoquer le cas dégradé 1
    Rejouer la séquence opérateur    requirements=${exigences_cas_1},SSS_TOME5_REQ_081,SSS_TOME5_REQ_121,SSS_TOME5_REQ_017,SSS_TOME5_REQ_105    mode=nominal

Vérifier l'affichage de l'IHM 2
    Contrôler les journaux
    ...    requirements=${exigences_cas_2}, SSS_TOME5_REQ_125
    Rejouer la séquence opérateur
    Vérifier l'affichage de l'IHM    ${DELAI}

Couper puis rétablir la liaison 3
    Provoquer le cas dégradé
    Provoquer le cas dégradé
    Provoquer le cas dégradé    requirements=SSS_TOME5_REQ_060,SSS_TOME5_REQ_036,SSS_TOME5_REQ_070

Provoquer le cas dégradé 4
    Rejouer la séquence opérateur
    Provoquer le cas dégradé    requirements=${exigences_cas_4}

Vérifier l'affichage de l'IHM 5
    Provoquer le cas dégradé    requirements=${exigences_cas_5}
    Couper puis rétablir la liaison    ${DELAI}
    Provoquer le cas dégradé

Couper puis rétablir la liaison 6
    Vérifier l'affichage de l'IHM
    ...    requirements=${exigences_cas_6}, SSS_TOME5_REQ_021    mode=nominal

Provoquer le cas dégradé 7
    Vérifier l'affichage de l'IHM    requirements=SSS_TOME5_REQ_039, SSS_TOME5_REQ_027
    Provoquer le cas dégradé
    Rejouer la séquence opérateur    ${DELAI}

Vérifier l'affichage de l'IHM 8
    Rejouer la séquence opérateur
    ...    requirements=${exigences_cas_8}

Provoquer le cas dégradé 9
    Provoquer le cas dégradé    ${DELAI}
    ...    requirements=SSS_TOME5_REQ_112

Couper puis rétablir la liaison 10
    Contrôler les journaux
    Contrôler les journaux    requirements=SSS_TOME5_REQ_070,SSS_TOME5_REQ_046

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
