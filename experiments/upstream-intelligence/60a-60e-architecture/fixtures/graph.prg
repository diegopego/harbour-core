FUNCTION FlowChain( p )
   RETURN Step01( p )

STATIC FUNCTION Step01( p )
   RETURN Step02( p )

STATIC FUNCTION Step02( p )
   RETURN Step03( p )

STATIC FUNCTION Step03( p )
   RETURN Step04( p )

STATIC FUNCTION Step04( p )
   RETURN Step05( p )

STATIC FUNCTION Step05( p )
   RETURN Step06( p )

STATIC FUNCTION Step06( p )
   RETURN Step07( p )

STATIC FUNCTION Step07( p )
   RETURN Step08( p )

STATIC FUNCTION Step08( p )
   RETURN Step09( p )

STATIC FUNCTION Step09( p )
   RETURN Step10( p )

STATIC FUNCTION Step10( p )
   RETURN Step11( p )

STATIC FUNCTION Step11( p )
   RETURN Step12( p )

STATIC FUNCTION Step12( p )
   RETURN p

FUNCTION FlowDiamond( p, q )
   RETURN LeftBranch( p ) + RightBranch( q )

STATIC FUNCTION LeftBranch( v )
   RETURN JoinLeaf( v )

STATIC FUNCTION RightBranch( v )
   RETURN JoinLeaf( v )

STATIC FUNCTION JoinLeaf( v )
   RETURN v

FUNCTION FlowUnknown( p )
   RETURN MissingProvider( p )

FUNCTION FlowMutual( n, p )
   IF n <= 0
      RETURN p
   ENDIF
   RETURN MutualBranch( n - 1, p )

STATIC FUNCTION MutualBranch( n, p )
   RETURN FlowMutual( n, p )
