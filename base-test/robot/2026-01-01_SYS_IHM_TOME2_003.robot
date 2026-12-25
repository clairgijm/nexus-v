*** Settings ***
Documentation    Fiche Robot du test SYS_IHM_TOME2_003.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_1}    SSS_TOME2_REQ_026,SSS_TOME2_REQ_035
${base_cas_4}    SSS_TOME2_REQ_109
${exigences_cas_4}    ${base_cas_4}
${exigences_cas_5}    SSS_TOME2_REQ_119
${base_cas_7}    SSS_TOME2_REQ_140
${exigences_cas_7}    ${base_cas_7}
${exigences_cas_10}    SSS_TOME2_REQ_136

*** Test Cases ***
Couper puis rétablir la liaison 1
    Documentation    @requirements: ${exigences_cas_1}
    Lancer le scénario nominal
    Couper puis rétablir la liaison
    Lancer le scénario nominal    ${DELAI}

Lancer le scénario nominal 2
    Documentation    @author: P. Durand
    ...    @requirements: SSS_TOME2_REQ_070
    ...    @writingStatus: validé
    Rejouer la séquence opérateur    ${DELAI}
    Couper puis rétablir la liaison
    Couper puis rétablir la liaison

Couper puis rétablir la liaison 3
    Documentation    @author: J. Martin
    ...    @requirements: SSS_TOME2_REQ_094
    ...    @writingStatus: en cours
    ...    @comment: à rejouer après chaque livraison
    Vérifier l'affichage de l'IHM
    Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 4
    Documentation    @author: L. Petit
    ...    @writingStatus: brouillon
    ...    @requirements: ${exigences_cas_4} SSS_TOME2_REQ_137
    Rejouer la séquence opérateur

Provoquer le cas dégradé 5
    Documentation    @requirements: ${exigences_cas_5}
    Lancer le scénario nominal
    Provoquer le cas dégradé
    Rejouer la séquence opérateur

Couper puis rétablir la liaison 6
    Documentation    @requirements: SSS_TOME2_REQ_032
    Provoquer le cas dégradé

Contrôler les journaux 7
    Documentation    @requirements: ${exigences_cas_7}
    ...    @author: M. Moreau
    ...    @writingStatus: validé
    Lancer le scénario nominal

Lancer le scénario nominal 8
    Documentation    @requirements: SSS_TOME2_REQ_137
    Couper puis rétablir la liaison
    Provoquer le cas dégradé    ${DELAI}

Rejouer la séquence opérateur 9
    Documentation    @author: L. Petit
    ...    @requirements: SSS_TOME2_REQ_108 SSS_TOME2_REQ_032 SSS_TOME2_REQ_035
    ...    @writingStatus: en cours
    ...    @comment: cas limite
    Provoquer le cas dégradé
    Vérifier l'affichage de l'IHM

Contrôler les journaux 10
    Documentation    @requirements: ${exigences_cas_10}
    Vérifier l'affichage de l'IHM

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
