*** Settings ***
Documentation    Fiche Robot du test SYS_PERF_FCT3_003.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_1}    SSS_FCT3_REQ_125
${exigences_cas_2}    SSS_FCT3_REQ_123
${exigences_cas_4}    SSS_FCT3_REQ_046
${base_cas_9}    SSS_FCT3_REQ_048
${exigences_cas_9}    ${base_cas_9}
${exigences_cas_12}    SSS_FCT3_REQ_006
${exigences_cas_14}    SSS_FCT3_REQ_113
${exigences_cas_15}    SSS_FCT3_REQ_015
${exigences_cas_16}    SSS_FCT3_REQ_135

*** Test Cases ***
Contrôler les journaux 1
    Documentation    @author: M. Moreau
    ...    @writingStatus: en cours
    ...    @comment: à rejouer après chaque livraison
    ...    @requirements: ${exigences_cas_1} SSS_FCT3_REQ_128
    Rejouer la séquence opérateur
    Lancer le scénario nominal    ${DELAI}

Contrôler les journaux 2
    Documentation    @author: P. Durand
    ...    @writingStatus: brouillon
    ...    @requirements: ${exigences_cas_2}
    ...    @comment: repris de la campagne V1
    Couper puis rétablir la liaison    ${DELAI}
    Couper puis rétablir la liaison
    Lancer le scénario nominal    ${DELAI}

Vérifier l'affichage de l'IHM 3
    Documentation    @requirements: SSS_FCT3_REQ_005 SSS_FCT3_REQ_139
    ...    @author: C. Bernard
    ...    @writingStatus: brouillon
    ...    @comment: à rejouer après chaque livraison
    Contrôler les journaux
    Vérifier l'affichage de l'IHM
    Vérifier l'affichage de l'IHM    ${DELAI}

Provoquer le cas dégradé 4
    Documentation    @author: L. Petit
    ...    @requirements: ${exigences_cas_4}
    ...    @writingStatus: en cours
    ...    @comment: dépend du simulateur
    Rejouer la séquence opérateur
    Vérifier l'affichage de l'IHM
    Couper puis rétablir la liaison

Provoquer le cas dégradé 5
    Documentation    @requirements: SSS_FCT3_REQ_143 SSS_FCT3_REQ_006
    Vérifier l'affichage de l'IHM

Vérifier l'affichage de l'IHM 6
    Documentation    @author: C. Bernard
    ...    @writingStatus: validé
    ...    @comment: à rejouer après chaque livraison
    ...    @requirements: SSS_FCT3_REQ_086
    Provoquer le cas dégradé

Vérifier l'affichage de l'IHM 7
    Documentation    @author: C. Bernard
    ...    @writingStatus: validé
    ...    @requirements: SSS_FCT3_REQ_139 SSS_FCT3_REQ_135
    ...    @comment: cas limite
    Lancer le scénario nominal
    Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 8
    Documentation    @requirements: SSS_FCT3_REQ_067
    ...    @author: L. Petit
    ...    @writingStatus: validé
    ...    @comment: cas limite
    Rejouer la séquence opérateur

Contrôler les journaux 9
    Documentation    @requirements: ${exigences_cas_9}
    ...    @author: J. Martin
    ...    @writingStatus: validé
    Lancer le scénario nominal

Vérifier l'affichage de l'IHM 10
    Documentation    @requirements: SSS_FCT3_REQ_137
    Contrôler les journaux
    Couper puis rétablir la liaison    ${DELAI}

Contrôler les journaux 11
    Documentation    @author: L. Petit
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_FCT3_REQ_060 SSS_FCT3_REQ_067 SSS_FCT3_REQ_128
    Vérifier l'affichage de l'IHM
    Rejouer la séquence opérateur

Lancer le scénario nominal 12
    Documentation    @requirements: ${exigences_cas_12}
    Contrôler les journaux    ${DELAI}

Vérifier l'affichage de l'IHM 13
    Documentation    @author: P. Durand
    ...    @requirements: SSS_FCT3_REQ_122
    ...    @writingStatus: brouillon
    Couper puis rétablir la liaison    ${DELAI}
    Vérifier l'affichage de l'IHM

Vérifier l'affichage de l'IHM 14
    Documentation    @author: M. Moreau
    ...    @writingStatus: en cours
    ...    @requirements: ${exigences_cas_14}
    Lancer le scénario nominal

Couper puis rétablir la liaison 15
    Documentation    @requirements: ${exigences_cas_15}
    Couper puis rétablir la liaison
    Lancer le scénario nominal    ${DELAI}
    Provoquer le cas dégradé

Lancer le scénario nominal 16
    Documentation    @author: J. Martin
    ...    @writingStatus: validé
    ...    @requirements: ${exigences_cas_16}
    Provoquer le cas dégradé    ${DELAI}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
