*** Settings ***
Documentation    Fiche Robot du test SYS_IHM_FCT2_003.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_1}    SSS_FCT2_REQ_014
${exigences_cas_2}    SSS_FCT2_REQ_005
${exigences_cas_5}    SSS_FCT2_REQ_129
${base_cas_7}    SSS_FCT2_REQ_062
${exigences_cas_7}    ${base_cas_7}
${exigences_cas_10}    SSS_FCT2_REQ_099,SSS_FCT2_REQ_121
${exigences_cas_11}    SSS_FCT2_REQ_064

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
    Documentation    @requirements: ${exigences_cas_1}
    Contrôler les journaux

Provoquer le cas dégradé 2
    Documentation    @requirements: ${exigences_cas_2} SSS_FCT2_REQ_062
    Provoquer le cas dégradé
    Contrôler les journaux

Rejouer la séquence opérateur 3
    Documentation    @requirements: SSS_FCT2_REQ_125 SSS_FCT2_REQ_005
    ...    @author: L. Petit
    ...    @writingStatus: en cours
    ...    @comment: dépend du simulateur
    Lancer le scénario nominal    ${DELAI}

Couper puis rétablir la liaison 4
    Documentation    @author: M. Moreau
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_FCT2_REQ_130
    Rejouer la séquence opérateur

Provoquer le cas dégradé 5
    Documentation    @requirements: ${exigences_cas_5} SSS_FCT2_REQ_086
    Lancer le scénario nominal
    Provoquer le cas dégradé
    Rejouer la séquence opérateur

Couper puis rétablir la liaison 6
    Documentation    @requirements: SSS_FCT2_REQ_027
    Provoquer le cas dégradé

Contrôler les journaux 7
    Documentation    @requirements: ${exigences_cas_7}
    ...    @author: M. Moreau
    ...    @writingStatus: validé
    Lancer le scénario nominal

Lancer le scénario nominal 8
    Documentation    @requirements: SSS_FCT2_REQ_121
    Couper puis rétablir la liaison
    Provoquer le cas dégradé    ${DELAI}

Rejouer la séquence opérateur 9
    Documentation    @author: L. Petit
    ...    @requirements: SSS_FCT2_REQ_086
    ...    @writingStatus: en cours
    ...    @comment: cas limite
    Provoquer le cas dégradé
    Vérifier l'affichage de l'IHM

Contrôler les journaux 10
    Documentation    @requirements: ${exigences_cas_10}
    Vérifier l'affichage de l'IHM

Contrôler les journaux 11
    Documentation    @requirements: ${exigences_cas_11}
    Provoquer le cas dégradé    ${DELAI}
    Vérifier l'affichage de l'IHM

Provoquer le cas dégradé 12
    Documentation    @requirements: SSS_FCT2_REQ_085
    Contrôler les journaux
    Vérifier l'affichage de l'IHM    ${DELAI}
    Rejouer la séquence opérateur

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
