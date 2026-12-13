*** Settings ***
Documentation    Fiche Robot du test SYS_IHM_FCT3_002.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_2}    SSS_FCT3_REQ_106,SSS_FCT3_REQ_075
${exigences_cas_8}    SSS_FCT3_REQ_072
${exigences_cas_9}    SSS_FCT3_REQ_032
${exigences_cas_10}    SSS_FCT3_REQ_133
${exigences_cas_17}    SSS_FCT3_REQ_076

*** Test Cases ***
Rejouer la séquence opérateur 1
    Documentation    @author: C. Bernard
    ...    @requirements: SSS_FCT3_REQ_026 SSS_FCT3_REQ_024
    ...    @writingStatus: brouillon
    Lancer le scénario nominal
    Vérifier l'affichage de l'IHM

Contrôler les journaux 2
    Documentation    @author: M. Moreau
    ...    @writingStatus: en cours
    ...    @comment: cas limite
    ...    @requirements: ${exigences_cas_2}
    Lancer le scénario nominal    ${DELAI}
    Vérifier l'affichage de l'IHM

Rejouer la séquence opérateur 3
    Documentation    @author: L. Petit
    ...    @requirements: SSS_FCT3_REQ_129 SSS_FCT3_REQ_075
    ...    @writingStatus: brouillon
    Lancer le scénario nominal
    Contrôler les journaux
    Lancer le scénario nominal

Provoquer le cas dégradé 4
    Documentation    @requirements: SSS_FCT3_REQ_116
    Contrôler les journaux    ${DELAI}

Rejouer la séquence opérateur 5
    Documentation    @author: M. Moreau
    ...    @writingStatus: validé
    ...    @comment: repris de la campagne V1
    ...    @requirements: SSS_FCT3_REQ_018 SSS_FCT3_REQ_034
    Contrôler les journaux
    Lancer le scénario nominal

Rejouer la séquence opérateur 6
    Documentation    @requirements: SSS_FCT3_REQ_001
    Vérifier l'affichage de l'IHM    ${DELAI}
    Contrôler les journaux
    Lancer le scénario nominal

Vérifier l'affichage de l'IHM 7
    Documentation    @requirements: SSS_FCT3_REQ_145 SSS_FCT3_REQ_032
    ...    @author: P. Durand
    ...    @writingStatus: brouillon
    Rejouer la séquence opérateur    ${DELAI}

Rejouer la séquence opérateur 8
    Documentation    @requirements: ${exigences_cas_8}
    Provoquer le cas dégradé
    Lancer le scénario nominal
    Provoquer le cas dégradé

Lancer le scénario nominal 9
    Documentation    @author: J. Martin
    ...    @requirements: ${exigences_cas_9}
    ...    @writingStatus: brouillon
    ...    @comment: cas limite
    Contrôler les journaux
    Couper puis rétablir la liaison

Provoquer le cas dégradé 10
    Documentation    @requirements: ${exigences_cas_10} SSS_FCT3_REQ_024
    ...    @author: M. Moreau
    ...    @writingStatus: en cours
    Contrôler les journaux
    Contrôler les journaux

Lancer le scénario nominal 11
    Documentation    @author: P. Durand
    ...    @requirements: SSS_FCT3_REQ_123 SSS_FCT3_REQ_129
    ...    @writingStatus: en cours
    ...    @comment: à rejouer après chaque livraison
    Contrôler les journaux
    Contrôler les journaux

Contrôler les journaux 12
    Documentation    @requirements: SSS_FCT3_REQ_069
    ...    @author: C. Bernard
    ...    @writingStatus: brouillon
    ...    @comment: cas limite
    Vérifier l'affichage de l'IHM
    Contrôler les journaux

Contrôler les journaux 13
    Documentation    @requirements: SSS_FCT3_REQ_065 SSS_FCT3_REQ_118
    Contrôler les journaux    ${DELAI}
    Rejouer la séquence opérateur
    Contrôler les journaux

Contrôler les journaux 14
    Documentation    @requirements: SSS_FCT3_REQ_034
    ...    @author: M. Moreau
    ...    @writingStatus: relu
    Contrôler les journaux
    Lancer le scénario nominal
    Provoquer le cas dégradé    ${DELAI}

Provoquer le cas dégradé 15
    Documentation    @requirements: SSS_FCT3_REQ_039
    ...    @author: M. Moreau
    ...    @writingStatus: relu
    Lancer le scénario nominal
    Rejouer la séquence opérateur    ${DELAI}
    Provoquer le cas dégradé

Couper puis rétablir la liaison 16
    Documentation    @requirements: SSS_FCT3_REQ_118
    Vérifier l'affichage de l'IHM

Lancer le scénario nominal 17
    Documentation    @author: J. Martin
    ...    @requirements: ${exigences_cas_17}
    ...    @writingStatus: validé
    Couper puis rétablir la liaison    ${DELAI}
    Lancer le scénario nominal
    Vérifier l'affichage de l'IHM    ${DELAI}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
