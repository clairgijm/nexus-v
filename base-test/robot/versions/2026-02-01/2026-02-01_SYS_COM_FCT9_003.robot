*** Settings ***
Documentation    Fiche Robot du test SYS_COM_FCT9_003.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${base_cas_2}    SSS_FCT9_REQ_061
${exigences_cas_2}    ${base_cas_2}
${exigences_cas_3}    SSS_FCT9_REQ_009
${base_cas_5}    SSS_FCT9_REQ_081
${exigences_cas_5}    ${base_cas_5}
${exigences_cas_6}    SSS_FCT9_REQ_046
${exigences_cas_8}    SSS_FCT9_REQ_109,SSS_FCT9_REQ_099
${exigences_cas_9}    SSS_FCT9_REQ_041, SSS_FCT9_REQ_068
${exigences_cas_13}    SSS_FCT9_REQ_059
${exigences_cas_14}    SSS_FCT9_REQ_063,SSS_FCT9_REQ_059

*** Test Cases ***
Couper puis rétablir la liaison 1
    Documentation    @requirements: SSS_FCT9_REQ_067
    ...    @author: C. Bernard
    ...    @writingStatus: en cours
    ...    @comment: repris de la campagne V1
    Vérifier l'affichage de l'IHM

Contrôler les journaux 2
    Documentation    @author: L. Petit
    ...    @requirements: ${exigences_cas_2}
    ...    @writingStatus: relu
    ...    @comment: cas limite
    Contrôler les journaux

Lancer le scénario nominal 3
    Documentation    @author: M. Moreau
    ...    @requirements: ${exigences_cas_3}
    ...    @writingStatus: validé
    Provoquer le cas dégradé    ${DELAI}

Couper puis rétablir la liaison 4
    Documentation    @author: M. Moreau
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_FCT9_REQ_008
    ...    @comment: repris de la campagne V1
    Contrôler les journaux

Rejouer la séquence opérateur 5
    Documentation    @author: P. Durand
    ...    @writingStatus: relu
    ...    @requirements: ${exigences_cas_5}
    ...    @comment: à rejouer après chaque livraison
    Rejouer la séquence opérateur
    Couper puis rétablir la liaison    ${DELAI}
    Vérifier l'affichage de l'IHM

Lancer le scénario nominal 6
    Documentation    @requirements: ${exigences_cas_6}
    ...    @author: M. Moreau
    ...    @writingStatus: relu
    ...    @comment: à rejouer après chaque livraison
    Contrôler les journaux
    Lancer le scénario nominal

Contrôler les journaux 7
    Documentation    @author: L. Petit
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_FCT9_REQ_017
    ...    @comment: repris de la campagne V1
    Lancer le scénario nominal
    Contrôler les journaux

Provoquer le cas dégradé 8
    Documentation    @requirements: ${exigences_cas_8}
    ...    @author: P. Durand
    ...    @writingStatus: brouillon
    Rejouer la séquence opérateur

Vérifier l'affichage de l'IHM 9
    Documentation    @requirements: ${exigences_cas_9}
    Rejouer la séquence opérateur

Provoquer le cas dégradé 10
    Documentation    @requirements: SSS_FCT9_REQ_110 SSS_FCT9_REQ_067
    ...    @author: L. Petit
    ...    @writingStatus: relu
    Rejouer la séquence opérateur

Contrôler les journaux 11
    Documentation    @author: M. Moreau
    ...    @writingStatus: relu
    ...    @comment: repris de la campagne V1
    ...    @requirements: SSS_FCT9_REQ_011
    Lancer le scénario nominal
    Vérifier l'affichage de l'IHM

Contrôler les journaux 12
    Documentation    @requirements: SSS_FCT9_REQ_099
    ...    @author: C. Bernard
    ...    @writingStatus: en cours
    ...    @comment: cas limite
    Couper puis rétablir la liaison

Contrôler les journaux 13
    Documentation    @author: M. Moreau
    ...    @writingStatus: relu
    ...    @requirements: ${exigences_cas_13}
    ...    @comment: cas limite
    Contrôler les journaux
    Contrôler les journaux    ${DELAI}

Couper puis rétablir la liaison 14
    Documentation    @author: L. Petit
    ...    @requirements: ${exigences_cas_14}
    ...    @writingStatus: validé
    ...    @comment: dépend du simulateur
    Vérifier l'affichage de l'IHM    ${DELAI}
    Couper puis rétablir la liaison

Rejouer la séquence opérateur 15
    Documentation    @requirements: SSS_FCT9_REQ_068
    ...    @author: L. Petit
    ...    @writingStatus: validé
    Vérifier l'affichage de l'IHM

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
