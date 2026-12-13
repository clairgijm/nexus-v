*** Settings ***
Documentation    Fiche Robot du test SYS_PERF_FCT2_004.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_1}    SSS_FCT2_REQ_086
${exigences_cas_2}    SSS_FCT2_REQ_029
${exigences_cas_4}    SSS_FCT2_REQ_013 SSS_FCT2_REQ_034 SSS_FCT2_REQ_029
${base_cas_8}    SSS_FCT2_REQ_119
${exigences_cas_8}    ${base_cas_8}, SSS_FCT2_REQ_126

*** Test Cases ***
Lancer le scénario nominal 1
    Documentation    @author: M. Moreau
    ...    @writingStatus: validé
    ...    @requirements: ${exigences_cas_1} SSS_FCT2_REQ_111 SSS_FCT2_REQ_131 SSS_FCT2_REQ_035
    Rejouer la séquence opérateur    ${DELAI}
    Vérifier l'affichage de l'IHM
    Vérifier l'affichage de l'IHM

Provoquer le cas dégradé 2
    Documentation    @author: P. Durand
    ...    @requirements: ${exigences_cas_2} SSS_FCT2_REQ_010 SSS_FCT2_REQ_051
    ...    @writingStatus: validé
    Contrôler les journaux
    Contrôler les journaux    ${DELAI}
    Lancer le scénario nominal

Couper puis rétablir la liaison 3
    Documentation    @requirements: SSS_FCT2_REQ_131 SSS_FCT2_REQ_051
    Contrôler les journaux

Lancer le scénario nominal 4
    Documentation    @author: M. Moreau
    ...    @requirements: ${exigences_cas_4}
    ...    @writingStatus: brouillon
    Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 5
    Documentation    @author: M. Moreau
    ...    @writingStatus: en cours
    ...    @requirements: SSS_FCT2_REQ_106 SSS_FCT2_REQ_050
    ...    @comment: repris de la campagne V1
    Lancer le scénario nominal
    Rejouer la séquence opérateur
    Lancer le scénario nominal    ${DELAI}

Contrôler les journaux 6
    Documentation    @author: J. Martin
    ...    @writingStatus: validé
    ...    @requirements: SSS_FCT2_REQ_082 SSS_FCT2_REQ_033 SSS_FCT2_REQ_106
    Lancer le scénario nominal    ${DELAI}

Contrôler les journaux 7
    Documentation    @author: P. Durand
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_FCT2_REQ_090 SSS_FCT2_REQ_035
    Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 8
    Documentation    @author: M. Moreau
    ...    @writingStatus: brouillon
    ...    @comment: cas limite
    ...    @requirements: ${exigences_cas_8}
    Vérifier l'affichage de l'IHM    ${DELAI}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
